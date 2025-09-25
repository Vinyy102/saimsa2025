# Excel Venues Upload Feature

## Overview
This feature allows administrators to upload venue information through an Excel file, making it easier to bulk-add venues to the system.

## Implementation Details

### 1. New Routes Added

#### `/upload_venues_excel` (GET)
- Displays the upload form for Excel venue files
- Only accessible to main administrators
- Shows available sports for reference

#### `/process_venues_excel` (POST)
- Processes the uploaded Excel file
- Validates venue data and adds venues to the database
- Provides detailed feedback on processing results

### 2. Template Files

#### `app/templates/venues/upload_venues_excel.html`
- Upload form with instructions
- Sample data table for reference
- Link to download sample Excel template
- List of available sports

### 3. Excel File Format

The Excel file must contain the following columns:
- **Name**: Venue name (e.g., "Netball Arena")
- **Sport**: Sport code (e.g., netball, soccer, darts)
- **Location**: Full address or description
- **Capacity**: Maximum number of spectators (optional)
- **Start Time**: Operating start time (24-hour format, e.g., 09:00)
- **End Time**: Operating end time (24-hour format, e.g., 18:00)

### 4. Features

- **Data Validation**: Validates all required fields and formats
- **Duplicate Prevention**: Checks for existing venue names
- **Sport Validation**: Ensures sport codes are valid
- **Time Calculation**: Automatically calculates matches_per_day based on operating hours
- **Error Handling**: Provides detailed error messages for each row
- **Audit Logging**: Logs venue creation events
- **File Cleanup**: Removes temporary files after processing

### 5. Access Points

- Added "Upload from Excel" button to the main Venues page
- Available in both the action buttons section and "no venues" section

### 6. Sample Data

A sample Excel file (`sample_venues_upload.xlsx`) is provided with example data for:
- Netball Arena
- Soccer Stadium
- Darts Hall
- Basketball Court
- Volleyball Beach

## Usage Instructions

1. Navigate to the Venues page
2. Click "Upload from Excel" button
3. Download the sample template if needed
4. Prepare your venue data in the required format
5. Upload the Excel file
6. Review the processing results

## Technical Implementation

The implementation follows the same pattern as the existing teams Excel upload feature:
- Uses pandas for Excel file processing
- Implements proper error handling and user feedback
- Integrates with existing audit logging system
- Follows security best practices for file uploads