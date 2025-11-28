 # Payroll Streamlit Web App

## Features
- Multi-user login (Admin / Employee)
- Employee management (CRUD)
- Attendance tracking (Part-Time)
- Payroll calculation with bonus/deductions/tax
- Analytics charts
- CSV & PDF export

## Deployment on Azure

1. Create an Azure Web App (Linux, Python 3.11+)
2. Create an Azure PostgreSQL server and configure DB
3. Set environment variables in Azure App Service:
   - POSTGRES_HOST
   - POSTGRES_DB
   - POSTGRES_USER
   - POSTGRES_PASSWORD
4. Push this repo to GitHub
5. Connect Azure Web App to GitHub repository
6. Set Startup Command:


