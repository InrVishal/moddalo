c = open('index.html', encoding='utf-8').read()
start = c.find('id="s-checkin"')
end = c.find('id="s-ai"')
chk_str = c[start:end]
print('Div opens:', chk_str.count('<div'))
print('Div closes:', chk_str.count('</div'))
