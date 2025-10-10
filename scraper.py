from playwright.sync_api import sync_playwright
import time
import os

# Create downloads folder
os.makedirs('data/rm', exist_ok=True)
os.makedirs('data/cd', exist_ok=True)

cases = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    
    # Need context for downloads
    context = browser.new_context(accept_downloads=True)
    page = context.new_page()
    
    page.goto("https://webpscxb.psc.state.md.us/DMS/home")
    
    # RM Cases: Click radio button
    page.click("text=Rulemaking No")
    
    for num in range(90, 85, -1):
        rm_case = {}
        # Fill search box
        page.fill("input[placeholder*='Search...']", f"RM{num}")
        
        # Click search button
        page.click("#ContentPlaceHolder1_btnSearch")

        # Wait for results
        time.sleep(3)

        # Extract text elements (get text, not elements)
        rm_case['rm_case_number'] = page.query_selector("#ContentPlaceHolder1_hCaseNum").text_content().strip().split(':')[-1].strip()
        rm_case['description'] = page.query_selector("#ContentPlaceHolder1_hCaseCaption").text_content().strip()
        rm_case['date'] = page.query_selector("#ContentPlaceHolder1_hFiledDate").text_content().strip().split(':')[-1].strip()

        documents = []
        rows = page.query_selector_all("#caserulepublicdata tbody tr")
        
        for row in rows:
            row_data = {}
            cells = row.query_selector_all("td")
            pdf_button = cells[0].query_selector(".btnOpenPdf")
            row_data['date'] = cells[2].text_content().strip()
            row_data['description'] = ' '.join(cells[1].text_content().strip().split())

            if pdf_button:
                pdf_button.click()
                page.wait_for_selector("#ModalOpenPdf", timeout=10000)
                time.sleep(2)
                
                iframe_element = page.query_selector("#ModalOpenPdf iframe.PdfIframe")
                if iframe_element:
                    iframe = iframe_element.content_frame()

                    if iframe:
                        # Wait for content to load in iframe
                        time.sleep(2)
                        # Download links
                        download_links = iframe.query_selector_all("a[id^='RptMailLogDocListV1_btnDownload_']")
                        files = []
                        
                        for link in download_links:
                            file = {}
                            filename = link.text_content().strip()
                            # Add .pdf extension if not present
                            if not filename.endswith('.pdf'):
                                filename = f"{filename}.pdf"
                            file['filename'] = filename

                            print(f"Downloading: {filename}")
                            
                            filepath = os.path.join('data', 'rm', filename)
                            
                            # Remove if exists
                            if os.path.exists(filepath):
                                os.remove(filepath)
                            
                            # Click the link to trigger download
                            with page.expect_download() as download_info:
                                link.click()
                                download = download_info.value
                            
                            # Save to data/rm/filename
                            download.save_as(filepath)
                            print(f"Saved to: {filepath}")
                            
                            file['filepath'] = filepath
                            files.append(file)
                            time.sleep(1)  # Brief pause between downloads
                        
                        row_data['files'] = files

                # Close modal
                close_btn = page.query_selector("button.close")
                close_btn.click()
                
                time.sleep(1)

            documents.append(row_data)
        
        rm_case['documents'] = documents  
        cases.append(rm_case)  

    # Cases: Click recent cases button
    # page.click('a[href="/DMS/recentcases"]')
    # time.sleep(1)

    # # extract all 20 most recent cases
    # rows = page.query_selector_all("#ContentPlaceHolder1_divRecentCases table.table.theme-table tbody tr")
    
    # # 5 most recent cases
    # for i, row in enumerate(rows[:5]):
    #     c_case={}
    #     case_link = row.query_selector("a[id^='ContentPlaceHolder1_RptRecentCasesList_lnkbtnCaseNum_']")
    #     if case_link:
    #         c_case['case_number'] = case_link.text_content().strip()
    #     c_case['date'] = row.query_selector("td i").text_content().strip()

    #     cell = row.query_selector("td")
    #     if cell:
    #         html = cell.inner_html()
    #         # Split on <br> and get text after it
    #         if '<br>' in html:
    #             after_br = html.split('<br>')[-1]
    #             # Remove quotes and extra whitespace
    #             c_case['description'] = after_br.strip().strip('"').strip()
        
    #     case_link.click()
    #     documents = []
    #     rows = page.query_selector_all("#casedata tbody tr")

        
    # print(cases)
    
    input("\nPress Enter to close...")  # This keeps browser open!
    browser.close()
