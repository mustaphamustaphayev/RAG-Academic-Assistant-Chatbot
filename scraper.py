import requests
from bs4 import BeautifulSoup
import time

def main():
    link_queue = ["https://bhos.edu.az"]
    
    link_done = []
    
    output_file = "mock_bhos_az.txt"
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("=== BHOS DATA ===\n")

    while len(link_queue) > 0:
        
        current_url = link_queue.pop(0)
        
        if current_url in link_done:
            continue
            
        print(f"Now reading: {current_url}")
        
        try:
        
            response = requests.get(current_url, timeout=5)
            soup = BeautifulSoup(response.text, 'html.parser')

            for link in soup.find_all('a', href=True):
                href = link['href']
                
                if any(x in href for x in ["/page/", "/news", "/contents", "/view/"]):
                    if href.startswith("/"):
                        full_link = "https://bhos.edu.az" + href
                    else:
                        full_link = href
                        
                    if full_link not in link_done and full_link not in link_queue:
                        link_queue.append(full_link)


            for rubbish in soup(["header", "footer", "nav", "aside", "form"]):
                rubbish.decompose()
           
            link_done.append(current_url)
           
            with open(output_file, "a", encoding="utf-8") as f: 
                f.write(f"\n\n--- MƏNBƏ: {current_url} ---\n")
                for paragraph in soup.find_all(['p', 'h1', 'h2', 'h3', 'li', 'td']): 
                    text = paragraph.text.strip()
                    if text: 
                        f.write(text + "\n")
            
            time.sleep(0.5)
            
        except:
            continue

    print("🎉 All BHOS pages found were successfully copied to the file!")

if __name__ == "__main__":
    main()