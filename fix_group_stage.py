# Script to fix the group_stage_service.py file by removing problematic code

file_path = r"c:\Users\Rafumane Masehle\OneDrive\Desktop\SAIMSA 2025\app\services\group_stage_service.py"

# Read the file
with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and remove the _set_teams method
new_lines = []
skip_lines = False
i = 0
while i < len(lines):
    line = lines[i]
    
    # Check if we're at the start of the _set_teams method
    if line.strip() == 'def _set_teams(self) -> None:' or (i > 0 and lines[i-1].strip() == 'def _set_teams(self) -> None:'):
        print(f"Found _set_teams method starting at line {i+1}")
        skip_lines = True
        # Skip this line and continue until we find the next method
        i += 1
        while i < len(lines):
            if lines[i].strip().startswith('@staticmethod') or lines[i].strip().startswith('def ') and '_set_teams' not in lines[i]:
                skip_lines = False
                break
            i += 1
        continue
    
    # Check if we're at a duplicate _calculate_groups_for_single_group method
    if (line.strip() == '@staticmethod' and 
        i + 1 < len(lines) and 
        lines[i+1].strip() == 'def _calculate_groups_for_single_group(total_teams: int) -> Tuple[int, List[int]]:'):
        # Check if this is the second occurrence by looking at surrounding context
        # We'll assume the first one is the correct one and remove duplicates
        print(f"Found potential duplicate _calculate_groups_for_single_group method at line {i+1}")
        # Skip this method
        i += 2  # Skip @staticmethod and def lines
        # Skip the method body
        while i < len(lines) and (lines[i].strip() == '' or lines[i].strip().startswith('#') or lines[i].strip().startswith('"""') or 'return num_groups, group_sizes' not in lines[i]):
            if 'return num_groups, group_sizes' in lines[i]:
                i += 1
                break
            i += 1
        continue
    
    # Add line to new content
    if not skip_lines:
        new_lines.append(line)
    i += 1

# Write the fixed file
with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("File fixed successfully!")