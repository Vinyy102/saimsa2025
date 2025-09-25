# Web-Based Excel Team Upload Instructions

## Overview

This document provides step-by-step instructions for using the web-based Excel team upload functionality in the SAIMSA 2025 system. This feature allows administrators to bulk upload team information with municipality, sport, and country data directly through the web interface.

## Prerequisites

1. **User Account**: You must have a Main Admin account to access this feature
2. **Excel File**: Prepare an Excel file with team data in the required format
3. **Browser**: Use a modern web browser (Chrome, Firefox, Edge, Safari)

## Step-by-Step Instructions

### Step 1: Log In to the System

1. Open your web browser and navigate to the SAIMSA 2025 application
2. Click on the "Login" button in the top right corner
3. Enter your Main Admin credentials:
   - **Username**: admin
   - **Password**: admin123 (default - change after first login)
4. Click "Login"

### Step 2: Navigate to the Upload Teams Page

1. After logging in, you'll see the main dashboard
2. In the main navigation menu, look for the "Upload Teams" link
3. Click on "Upload Teams" to go to the upload page

### Step 3: Review Upload Instructions

1. The upload page displays detailed instructions
2. Review the required Excel format:
   - **Municipality**: Municipality name (optional)
   - **Country**: Country name (optional)
   - **Sport**: Sport code (required)
   - **Team Name**: Team name (required)
   - **Coach**: Coach name (optional)
3. Check the list of available sports and their codes

### Step 4: Prepare Your Excel File

Create an Excel file with the following structure:

#### Sample Excel Format:
```
Municipality,Country,Sport,Team Name,Coach
Johannesburg,South Africa,netball,Lightning Queens,Sarah Johnson
Cape Town,South Africa,soccer,Thunder Strikers,Mike Anderson
Bulawayo,Zimbabwe,darts,Sharp Shooters,Tom Wilson
```

#### Required Columns:
1. **Municipality** (Optional): Municipality name that will be prepended to the team name
2. **Country** (Optional): Country name for the team
3. **Sport** (Required): Sport code (e.g., netball, soccer, darts)
4. **Team Name** (Required): Name of the team
5. **Coach** (Optional): Coach name

#### Important Notes:
- The first row must contain column headers exactly as shown
- Sport codes are case-sensitive
- Team names must be unique within each sport
- File must be in .xlsx or .xls format

### Step 5: Upload the Excel File

1. Click the "Choose File" button
2. Navigate to your prepared Excel file
3. Select the file and click "Open"
4. Verify the correct file is selected
5. Click the "Upload and Process" button

### Step 6: Review Upload Results

1. The system will process your Excel file
2. You'll see detailed feedback for each row:
   - **Success messages** for teams that were added
   - **Warning messages** for rows that were skipped
   - **Error messages** for any processing issues
3. Summary information will show:
   - Number of teams successfully added
   - Number of rows skipped
   - Sports that were processed

### Step 7: Verify Teams Were Added

1. Navigate to the "Teams" page from the main menu
2. You can filter teams by sport to verify they were added correctly
3. Check that team names include municipality prefixes where applicable
4. Verify that country information is stored correctly

## Error Handling and Troubleshooting

### Common Issues and Solutions

#### "No file selected" Error
- **Cause**: No file was selected before clicking "Upload and Process"
- **Solution**: Click "Choose File" and select your Excel file

#### "Invalid file format" Error
- **Cause**: File is not in .xlsx or .xls format
- **Solution**: Convert your file to Excel format

#### "Missing sport code or team name" Warnings
- **Cause**: Required fields are missing in one or more rows
- **Solution**: Check that all rows have values in Sport and Team Name columns

#### "Invalid sport code" Warnings
- **Cause**: Sport code doesn't match any available sports
- **Solution**: Check the list of available sports on the upload page and use correct codes

#### "Team already exists" Warnings
- **Cause**: A team with the same name already exists for that sport
- **Solution**: Either delete the existing team or use a different team name

### Getting Detailed Error Information

Each row processed will show specific feedback:
- **Success**: Green message indicating the team was added
- **Warning**: Yellow message indicating the row was skipped with reason
- **Error**: Red message indicating a processing problem

## Best Practices

### Before Uploading
1. **Validate Data**: Check that all required fields are filled
2. **Check Sport Codes**: Verify sport codes match those listed in the system
3. **Avoid Duplicates**: Check that team names are unique within each sport
4. **Backup Database**: Consider backing up your database before bulk uploads

### During Upload
1. **Monitor Progress**: Watch the feedback messages as the file processes
2. **Note Issues**: Make note of any warnings or errors for follow-up
3. **Don't Refresh**: Avoid refreshing the page during processing

### After Upload
1. **Verify Results**: Check that teams appear correctly in the Teams list
2. **Check Counts**: Verify the expected number of teams were added
3. **Review Warnings**: Address any skipped rows if necessary

## Sample Excel Templates

### Basic Template
```
Municipality,Country,Sport,Team Name,Coach
,,,,
,,,,
```

### Completed Example
```
Municipality,Country,Sport,Team Name,Coach
Johannesburg,South Africa,netball,Lightning Queens,Sarah Johnson
Cape Town,South Africa,soccer,Thunder Strikers,Mike Anderson
Durban,South Africa,darts,Ocean Warriors,James Wilson
Pretoria,South Africa,volleyball_female,TUKS Queens,Emma Davis
Bloemfontein,South Africa,volleyball_male,Free State Kings,Robert Brown
Bulawayo,Zimbabwe,netball,Matabeleland Stars,Chris Parker
Harare,Zimbabwe,soccer,Highlanders United,Lisa Morgan
Gaborone,Botswana,darts,Desert Eagles,Anna Taylor
Maseru,Lesotho,volleyball_male,Mountain Crushers,David Wilson
```

## Available Sports

The system supports the following sports:

| Sport Code | Sport Name |
|------------|------------|
| netball | Netball |
| netball40 | Netball 40+ |
| soccer | Soccer |
| soccer40 | Soccer 40+ |
| darts | Darts |
| volleyball_female | Volleyball (Female) |
| volleyball_male | Volleyball (Male) |
| volleyball_mixed | Volleyball (Mixed) |
| snooker_singles | Snooker (Singles) |
| snooker_doubles | Snooker (Doubles) |
| lawn_tennis_female | Lawn Tennis (Female) |
| lawn_tennis_male | Lawn Tennis (Male) |
| lawn_tennis_mixed | Lawn Tennis (Mixed) |
| table_tennis_female | Table Tennis (Female) |
| table_tennis_male | Table Tennis (Male) |
| table_tennis_mixed | Table Tennis (Mixed) |
| chess | Chess |
| morabaraba | Morabaraba |
| owela | Owela |
| ring_board | Ring Board |

## Technical Details

### File Processing
- Maximum file size: Limited by server configuration
- Supported formats: .xlsx and .xls
- Processing method: Server-side using pandas library
- Database operations: Transactional with rollback on errors

### Security Features
- File type validation
- Size limits
- Authentication required
- Authorization checks (Main Admin only)

### Performance Considerations
- Large files may take longer to process
- System processes one file at a time
- Database transactions ensure data consistency

## Support

If you encounter issues with the Excel upload functionality:

1. **Check Error Messages**: Review specific error messages for guidance
2. **Validate File Format**: Ensure your Excel file matches the required format
3. **Verify Sport Codes**: Confirm sport codes are correct and available
4. **Contact Support**: Reach out to system administrators for assistance

## Conclusion

The web-based Excel team upload functionality provides an efficient way to add multiple teams with municipality, sport, and country information. By following these instructions and best practices, you can successfully upload team data and ensure it's correctly stored in the system.