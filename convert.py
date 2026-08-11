with open('ps_output.txt', 'r', encoding='utf-16') as f:
    content = f.read()
with open('ps_output_utf8.txt', 'w', encoding='utf-8') as f:
    f.write(content)
print("Conversion done!")
