# CSMS Administrator Manual

## Administration Overview

Administrators manage the system configuration, user accounts, security, and system health.

## User Management

### Create User Account

1. Click **Admin Panel** (top right)
2. Click **Users** > **Add User**
3. Enter:
   - **Email**: User's email
   - **First Name**: User's first name
   - **Last Name**: User's last name
   - **Role**: Select role
   - **Department**: Optional
4. Click **Send Invitation**
5. User receives email with setup link

### User Roles

| Role | Permissions |
|------|-------------|
| **Admin** | Full system access, user management |
| **Instructor** | View/edit own schedule, view reports |
| **Staff** | Create schedules, manage data |
| **Student** | View own timetable |
| **Guest** | Read-only access |

### Manage User Permissions

1. Click **Admin Panel** > **Users**
2. Select user
3. Click **Permissions**
4. Toggle permissions on/off
5. Click **Save**

### Reset User Password

1. Select user in admin panel
2. Click **More** > **Reset Password**
3. System sends reset email
4. User sets new password

### Deactivate User

1. Select user
2. Click **More** > **Deactivate**
3. User loses system access
4. Can reactivate later

## System Configuration

### Academic Calendar

#### Create Semester

1. Click **Admin Panel** > **Academic Calendar**
2. Click **+ Add Semester**
3. Enter:
   - **Code**: Semester identifier (2024-1)
   - **Name**: Full name (Spring 2024)
   - **Start Date**: Begin date
   - **End Date**: End date
   - **School Year**: Academic year
   - **Semester Number**: 1 or 2
4. Click **Save**

#### Define Holidays

1. In Academic Calendar
2. Click **Holidays** tab
3. Click **+ Add Holiday**
4. Enter dates and holiday name
5. Click **Save**

#### Set Active Semester

1. In Academic Calendar
2. Select semester
3. Click **Set as Active**
4. System uses for schedules by default

### Working Hours & Breaks

1. Click **Admin Panel** > **Settings**
2. Set:
   - **Working Hours Start**: (e.g., 08:00)
   - **Working Hours End**: (e.g., 17:00)
   - **Lunch Break**: Start/end times
   - **Tea Break**: Times if applicable
3. Click **Save**

### Time Slots

1. Click **Admin Panel** > **Time Slots**
2. System auto-generates based on settings
3. Can manually add/remove slots
4. Mark slots as available/unavailable

## Security & Access Control

### Enable Two-Factor Authentication

1. Click **Admin Panel** > **Security**
2. Toggle **2FA Required**
3. Users must enable 2FA on next login

### Manage API Keys

1. Click **Admin Panel** > **API Keys**
2. Click **+ Generate Key**
3. Set permissions and expiration
4. Share securely with integrations
5. Revoke keys when no longer needed

### View Audit Logs

1. Click **Admin Panel** > **Audit Logs**
2. Filter by:
   - User
   - Action type
   - Date range
   - Resource
3. View who did what when

### Backup & Restore

#### Create Backup

1. Click **Admin Panel** > **Backup**
2. Click **Create Backup**
3. Choose:
   - **Full**: All data
   - **Partial**: Selected semester
   - **Scheduled**: Automated backup
4. Backup starts (may take time)
5. Download when complete

#### Restore Backup

1. Click **Admin Panel** > **Backup**
2. Click **Restore**
3. Select backup file
4. Choose:
   - **Full Restore**: Replace all data
   - **Merge**: Add to existing data
5. Confirm and restore

#### Automated Backups

1. Click **Admin Panel** > **Backup** > **Schedule**
2. Set backup frequency (daily, weekly)
3. Set retention period
4. System auto-backs up at scheduled times

## System Monitoring

### Health Dashboard

1. Click **Admin Panel** > **Health**
2. View:
   - **Server Status**: Up/Down
   - **Database**: Connection status
   - **Cache**: Redis status
   - **Disk Space**: Storage usage
   - **CPU/Memory**: Resource usage

### Performance Metrics

1. Click **Admin Panel** > **Analytics**
2. View:
   - **API Response Times**: Performance
   - **Active Users**: Concurrent usage
   - **Database Queries**: Load analysis
   - **Error Rates**: System health

### Error Logs

1. Click **Admin Panel** > **Logs**
2. Filter by:
   - Error level (Error, Warning, Info)
   - Date range
   - Module
3. View error details and stack traces

## Data Management

### Import Data

1. Click **Admin Panel** > **Data Management**
2. Click **Import**
3. Select file (CSV, Excel, JSON)
4. Map columns to fields
5. Preview data
6. Click **Import**

### Export Data

1. Click **Admin Panel** > **Data Management**
2. Click **Export**
3. Select:
   - What to export (users, schedules, etc.)
   - Format (CSV, Excel, JSON)
   - Filters/date range
4. Click **Export**
5. Download file

### Data Cleanup

1. Click **Admin Panel** > **Data Management**
2. Click **Cleanup**
3. Select:
   - **Old Schedules**: Archive past semesters
   - **Inactive Users**: Deactivate unused accounts
   - **Duplicate Data**: Remove duplicates
4. Preview changes
5. Confirm cleanup

### Database Optimization

1. Click **Admin Panel** > **Database**
2. Click **Optimize**
3. System:
   - Removes unused indexes
   - Optimizes table structure
   - Rebuilds indexes
   - Analyzes queries
4. Takes 5-30 minutes depending on size

## Email Configuration

### SMTP Settings

1. Click **Admin Panel** > **Email**
2. Configure:
   - **SMTP Server**: mail.provider.com
   - **Port**: Usually 587 or 465
   - **Username**: Your email
   - **Password**: App-specific password
   - **From Address**: noreply@csms.local
   - **From Name**: CSMS System
3. Click **Test Email** to verify
4. Click **Save**

### Email Templates

1. Click **Admin Panel** > **Email** > **Templates**
2. Edit templates for:
   - User invitation
   - Password reset
   - Schedule notifications
   - Conflict alerts
3. Customize text and variables
4. Click **Save**

## AI Configuration (Optional)

### Enable AI Features

1. Click **Admin Panel** > **AI Settings**
2. Toggle **Enable AI Features**
3. Enter OpenAI API key if using
4. Configure:
   - **Model**: GPT-4 or GPT-3.5
   - **Temperature**: Creativity level (0-1)
   - **Max Tokens**: Response length limit
5. Click **Save**

### AI Optimization Settings

1. In **AI Settings**
2. Configure optimization preferences:
   - **Priority**: Balance conflicts, workload, or rooms
   - **Constraints**: Hard constraints vs soft
   - **Learning**: Enable AI learning from changes
3. Click **Save**

## Maintenance

### Scheduled Maintenance

1. Click **Admin Panel** > **Maintenance**
2. Click **Schedule Maintenance**
3. Set:
   - **Date & Time**: When to perform
   - **Duration**: Expected time needed
   - **Message**: User notification message
4. System displays maintenance mode
5. Users cannot access during maintenance

### Clear Cache

1. Click **Admin Panel** > **Performance**
2. Click **Clear Cache**
3. Clears all cached data
4. First requests after will be slower
5. System rebuilds cache gradually

### Restart Services

1. Click **Admin Panel** > **Services**
2. Select service to restart:
   - Backend API
   - Database
   - Cache (Redis)
3. Click **Restart**
4. Service restarts (may cause brief downtime)

## Reports & Analytics

### System Usage Report

1. Click **Admin Panel** > **Reports**
2. Click **System Usage**
3. View:
   - **Active Users**: Daily/monthly
   - **API Calls**: Usage patterns
   - **Storage**: Data consumption
   - **Top Features**: Most used features
4. Export report

### User Activity Report

1. Click **Admin Panel** > **Reports**
2. Click **User Activity**
3. See:
   - Login times
   - Features used
   - Changes made
   - Inactive users
4. Filter by date/user/action

### System Health Report

1. Click **Admin Panel** > **Reports**
2. Click **System Health**
3. View:
   - Uptime percentage
   - Error rates
   - Performance trends
   - Resource utilization

## Troubleshooting

### Application Won't Start

1. Check server logs: `docker-compose logs`
2. Verify database connection
3. Check environment variables
4. Restart services: `docker-compose restart`

### High Memory Usage

1. Click **Admin Panel** > **Performance**
2. Click **Clear Cache**
3. Review audit logs for excessive operations
4. Optimize database if needed
5. Consider server upgrade

### Slow Performance

1. Check **Health Dashboard**
2. Optimize database
3. Clear cache
4. Review slow query logs
5. Consider adding indexes

### Email Not Sending

1. Verify SMTP settings
2. Check firewall/port access
3. Review email logs
4. Test with **Test Email** button
5. Check email provider API limits

## Compliance & Legal

### GDPR Compliance

1. Click **Admin Panel** > **Compliance**
2. Configure:
   - **Data Retention**: How long to keep data
   - **User Rights**: Enable data export/deletion
   - **Consent**: Require user consent
3. Generate compliance reports

### Data Retention Policies

1. In **Compliance**
2. Set retention periods for:
   - User accounts (after deletion)
   - Schedules (archived)
   - Audit logs
   - Backups
3. System auto-deletes when expired

## Support & Documentation

### View Documentation

1. Click **Help** icon (top right)
2. Search documentation
3. Browse by category
4. View API documentation

### Contact Support

- **Email**: admin-support@csms.local
- **Phone**: +1-XXX-XXX-XXXX (ext. 0 for admin)
- **Ticketing**: admin.csms.local/support

### Provide Feedback

1. Click **Help** > **Feedback**
2. Report issues or suggest features
3. Include screenshots if helpful
4. Development team reviews feedback
