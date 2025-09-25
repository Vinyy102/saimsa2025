# Adding "Teams from Excel" to the Menu Dropdown

## Overview
This document explains how to add the "Teams from Excel" functionality to the main navigation dropdown menu in the SAIMSA 2025 application.

## Current Implementation
The "Upload Teams from Excel" functionality is already implemented in the application:

1. **Route**: `/upload_teams_excel` (GET request)
2. **Template**: `teams/upload_teams_excel.html`
3. **Function**: `upload_teams_excel()` in `routes.py`
4. **Permission**: Only accessible to main administrators (users with `can_manage_admins()` permission)

## Required Change
Add a link to the "Teams from Excel" page in the main navigation dropdown menu in `base.html`.

## Location to Modify
File: `app/templates/base.html`
Section: Navigation dropdown menu (around line 650-670)

## Code to Add
Insert the following line within the authenticated admin section of the dropdown menu:

```html
<a href="{{ url_for('main.upload_teams_excel') }}">엑 Teams from Excel</a>
```

This should be placed after the "Fixtures" link and before the "User Management" link.

## Complete Context
The modified section should look like this:

```html
{% if current_user.is_authenticated %}
    <a href="{{ url_for('main.group_matches') }}">📊 Group Stage</a>
    {% if current_user.can_manage_admins() %}
        <a href="{{ url_for('main.tournament_page') }}">🏅 Tournament</a>
        <a href="{{ url_for('main.tournament_management') }}">⚙️ Tournament Management</a>
        <a href="{{ url_for('main.venues') }}">🏟️ Venues</a>
        <a href="{{ url_for('main.fixtures') }}">📋 Fixtures</a>
        <a href="{{ url_for('main.upload_teams_excel') }}">엑 Teams from Excel</a>
    {% endif %}
    <a href="{{ url_for('auth.user_management') }}">👥 User Management</a>
    <a href="{{ url_for('auth.profile') }}">👤 Profile</a>
    <a href="{{ url_for('auth.logout') }}">🚪 Logout ({{ current_user.username }})</a>
{% else %}
    <a href="{{ url_for('auth.login') }}">🔐 Admin Login</a>
{% endif %}
```

## Testing
After making this change, verify that:

1. The link appears in the dropdown menu for authenticated users with admin permissions
2. Clicking the link navigates to the "Upload Teams from Excel" page
3. The page displays correctly with:
   - Instructions for Excel file format
   - File upload form
   - Sample data table
4. Non-admin users cannot access the page (proper permission checking)

## Functionality
The "Upload Teams from Excel" page allows administrators to:
- Upload an Excel file containing team information
- Add multiple teams across different sports at once
- Follow a specific format with columns: Sport, Team Name, Coach

## Security
The route is protected and only accessible to authenticated users with main administrator privileges, ensuring that only authorized personnel can add teams to the system.