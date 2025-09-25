#!/usr/bin/env python3

def clean_routes_file():
    """Remove duplicate generate_specific_sports_tournaments functions from routes.py"""
    
    # Read the original file
    with open('app/routes.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Find all lines with the duplicate route decorators
    duplicate_lines = []
    for i, line in enumerate(lines):
        if "@main.route('/generate_specific_sports_tournaments'" in line:
            duplicate_lines.append(i)
    
    print(f"Found {len(duplicate_lines)} instances of the route decorator")
    
    # Keep only the first instance (at index 1929 based on our earlier grep)
    # Remove the duplicates at the end of the file
    if len(duplicate_lines) > 1:
        # Remove from the end to avoid index shifting issues
        # We want to keep the first one (index 0 in duplicate_lines) and remove the rest
        lines_to_remove = []
        for i in range(len(duplicate_lines) - 1, 0, -1):
            line_idx = duplicate_lines[i]
            # Remove the decorator and the following @login_required line
            lines_to_remove.extend([line_idx, line_idx + 1])
        
        # Sort in descending order to remove from the end first
        lines_to_remove.sort(reverse=True)
        
        print(f"Removing {len(lines_to_remove)} duplicate lines")
        
        for line_idx in lines_to_remove:
            if line_idx < len(lines):
                print(f"Removing line {line_idx}: {lines[line_idx].strip()}")
                lines.pop(line_idx)
    
    # Write the cleaned file
    with open('app/routes_cleaned.py', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print("Cleaned file saved as app/routes_cleaned.py")

if __name__ == "__main__":
    clean_routes_file()