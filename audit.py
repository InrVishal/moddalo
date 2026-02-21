import re

files = ['checkin.html', 'gamify.html', 'documents.html', 'therapy.html', 'diet.html']
for f in files:
    try:
        content = open(f, encoding='utf-8').read()
        active = re.findall('class="screen active" id="([^"]+)"', content)
        # Find all screen ids
        all_div_screens = re.findall('id="(s-[a-z\\-]+)"', content)
        unique_screens = list(dict.fromkeys(all_div_screens))
        chat_ids = list(dict.fromkeys(re.findall('id="(chatWrap[A-Za-z]*)"', content)))
        print("--- " + f + " ---")
        print("  ACTIVE: " + str(active))
        print("  SCREENS: " + str(unique_screens[:8]))
        print("  CHATS: " + str(chat_ids))
    except Exception as e:
        print(f + " ERROR: " + str(e))
