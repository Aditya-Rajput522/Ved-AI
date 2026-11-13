from integrations.desktop.desktop_mcp import list_directory

result = list_directory(".")
print(f"Total items: {len(result)}")
print(f"Files: {sum(1 for item in result if not item['directory'])}")
print(f"Directories: {sum(1 for item in result if item['directory'])}")
print()
for item in result:
    marker = "[DIR]" if item["directory"] else "[FILE]"
    print(f"  {marker} {item['name']}")
