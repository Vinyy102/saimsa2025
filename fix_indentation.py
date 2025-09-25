# Script to fix the indentation error in routes.py

# Read the original file
with open('app/routes.py', 'r') as f:
    content = f.read()

# Find the problematic section and fix it
# Look for the malformed section and replace it with correct code
start_marker = "    # Build PDF\n    doc.build(story)"
end_marker = "@main.route('/')"

# Find the start and end positions
start_pos = content.find(start_marker)
end_pos = content.find(end_marker, start_pos)

if start_pos != -1 and end_pos != -1:
    # Extract the part before the problematic section
    before = content[:start_pos + len(start_marker)]
    
    # Extract the part after the problematic section
    after_pos = content.find("def index():", end_pos)
    after = content[after_pos-1:] if after_pos != -1 else content[end_pos:]
    
    # Create the fixed content
    fixed_content = before + "\n    buf.seek(0)\n    \n    # Create response\n    from flask import make_response\n    response = make_response(buf.getvalue())\n    response.headers['Content-Type'] = 'application/pdf'\n    response.headers['Content-Disposition'] = 'attachment; filename=tournament_data.pdf'\n    \n    return response\n\n\n" + after
    
    # Write the fixed content to the file
    with open('app/routes.py', 'w') as f:
        f.write(fixed_content)
    
    print("File fixed successfully!")
else:
    print("Could not find the problematic section")