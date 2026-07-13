import sqlite3
import xml.etree.ElementTree as ET
import os

def migrate():
    conn = sqlite3.connect('loot.db')
    cursor = conn.cursor()
    
    # 1. Ensure the table exists with all required columns
    cursor.execute('''CREATE TABLE IF NOT EXISTS items (
        name TEXT PRIMARY KEY, category TEXT, value REAL, 
        weight REAL, book TEXT, damage TEXT, effects TEXT)''')

    # 2. Process your XML files
    for filename in ['item.xml', 'equipment.xml']:
        if os.path.exists(filename):
            print(f"Processing {filename}...")
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                # Wrap in root to fix ParseErrors
                root = ET.fromstring(f"<root>{content}</root>")
                
                for item in root.findall('item'):
                    name = (item.find('name').text or "Unknown").lower().replace(" ", "_").replace("'", "")
                    cat = item.find('category').text or "General"
                    
                    # Extract clean text from full_text
                    full_text_node = item.find('full_text')
                    effects = "".join(full_text_node.itertext()) if full_text_node is not None else ""
                    
                    cursor.execute("INSERT OR IGNORE INTO items (name, category, value, weight, book, damage, effects) VALUES (?, ?, ?, ?, ?, ?, ?)",
                                   (name, cat, 0, 0, "SRD 3.5", None, effects[:500]))
            print(f"Successfully imported: {filename}")
    
    conn.commit()
    conn.close()
    print("Migration complete!")

if __name__ == "__main__":
    migrate()