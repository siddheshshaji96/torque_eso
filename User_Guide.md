# Email Campaign Automation tool

## Table of Contents
* [Introduction](#1introduction)
*  [Running Campaign Translation](#2-running-campaign-translation)
    * [CSV Preparation](#csv-preparation)
    * [Upload the CSV](#upload-the-csv)
    * [Start the process](#start-the-process)
    * [Logging](#logging)


## 1.Introduction
This tool is designed to help you create language versions for an existing email campaign in Emarsys.

[⬆ Back to Top](#table-of-contents)

## 2. Running Campaign Translation
Before you begin, ensure you have completed the setup in the [README.md](README.md)

[⬆ Back to Top](#table-of-contents)

### CSV Preparation

**The tool relies on a specific CSV structure to map data correctly.**

Locate the sample file: Go to the /resources folder in the application directory and open **[csv_mapping.csv](resources/csv_mapping.csv)**.

Format Your Data: Populate your own data following the exact column headers provided in the sample.

**The first two rows must not be changed**
csv columns:
* Column-1 (language): locale code in the format LL-CC (LL:the language code, CC: the country code).
* Column-2 (master template): the id of the campaign to be translated.
* Column-3 (delivery_id): this column is skipped, not needed
* column-4 (from name): This is used in the email basics, "From"
* column-5 (title): this column is skipped, not needed
* column-8 (preheader): This is used in the email basics, "Preheader"
* column-9 (subject line): This is used in the email basics, "subject"

The following columns include the campaign content, the block id (e-editable-block) and block ref (e-editable), to be added in second row in this format [blockId|block-ref]

Note: Ensure your file is saved in UTF-8 encoding to support special characters in different languages.

[⬆ Back to Top](#table-of-contents)

### Upload the CSV
Use **Upload CSV** button in the UI to upload and visualize the csv

After upload is finished the UI is showing the csv content
The UI provide three filters:
Campaign: to include or exclude campaigns from the execution
Language: to include or exclude specific languages from the execution
Show Columns: to view specific columns, this doesn't affect the execution

Hint: use the **eye** icon on the right side to select and deselect

[⬆ Back to Top](#table-of-contents)

### Start the process
After uploading the CSV and validating its content, click on **Upload & Run** to start the process.
After the process started, you will need to wait for the Chrome Window to open. This can take some time. Login as soon as you see the Login page. After successfully logging in, you can let the automation do its thing alone and continue to do other things on your system.

[⬆ Back to Top](#table-of-contents)

### Logging
Click on **Show Logs** to view real time logging
