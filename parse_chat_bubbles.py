from bs4 import BeautifulSoup
import re

def parse_bubbles():
    with open("chat_diagnostic.html", "r", encoding="utf-8") as f:
        html = f.read()
        
    soup = BeautifulSoup(html, "html.parser")
    
    target_texts = ["I'll do it", "After reaching home", "I'll mog the fuck out", "chadlite aagya"]
    
    for text in target_texts:
        print(f"\n==================================================")
        print(f"SEARCHING FOR: '{text}'")
        print(f"==================================================")
        
        # Find element containing this text
        elements = soup.find_all(text=re.compile(re.escape(text)))
        print(f"Found {len(elements)} matching text nodes.")
        
        for idx, el in enumerate(elements):
            parent = el.parent
            print(f"\nMatch {idx}:")
            print(f"  Parent Tag: {parent.name} | Classes: {parent.get('class', [])}")
            
            # Print ancestor chain
            curr = parent
            level = 0
            while curr and level < 8:
                print(f"    Ancestor {level}: tag={curr.name} class={curr.get('class', [])} attrs={ {k:v for k,v in curr.attrs.items() if k != 'class'} }")
                curr = curr.parent
                level += 1

if __name__ == "__main__":
    parse_bubbles()
