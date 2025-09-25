# Simple indentation fix script

with open('app/services/group_stage_service.py', 'r') as f:
    content = f.read()

# Fix the indentation issues
content = content.replace('if max(group_sizes) > 7:\nraise ValueError', 'if max(group_sizes) > 7:\n        raise ValueError')
content = content.replace('if max(group_sizes) > 8:\nraise ValueError', 'if max(group_sizes) > 8:\n        raise ValueError')

# Write the fixed content
with open('app/services/group_stage_service_fixed.py', 'w') as f:
    f.write(content)

# Replace the original file
import os
os.replace('app/services/group_stage_service_fixed.py', 'app/services/group_stage_service.py')

print("Indentation fixed successfully!")