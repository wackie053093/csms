# CSMS User Manual

## Getting Started

### Login

1. Open the CSMS application at http://localhost:3000
2. Enter your email and password
3. Click "Login"
4. You'll be redirected to the dashboard

### Dashboard Overview

The dashboard provides:
- **Quick Statistics**: Key metrics at a glance
- **Upcoming Classes**: Next scheduled classes
- **Recent Activity**: Latest system actions
- **Notifications**: System alerts and messages
- **Performance Metrics**: Teaching load, room utilization

## Core Modules

### 1. Instructors

#### View Instructors

1. Click **Instructors** in sidebar
2. View list of all instructors
3. Filter by department or search by name

#### Add New Instructor

1. Click **+ Add Instructor** button
2. Fill in the form:
   - **Email**: Unique email address
   - **First Name**: Instructor's first name
   - **Last Name**: Instructor's last name
   - **Employee ID**: Unique identifier
   - **Department**: Select department
   - **Specialization**: Area of expertise
   - **Qualification**: Degree/Certification
   - **Max Hours/Week**: Maximum teaching hours
3. Click **Save**

#### Edit Instructor

1. Click instructor name in list
2. Click **Edit** button
3. Modify details
4. Click **Save**

#### View Schedule

1. Select instructor
2. Click **View Schedule**
3. See all assigned classes

### 2. Programs

#### Create Program

1. Click **Programs** in sidebar
2. Click **+ Add Program**
3. Fill in:
   - **Code**: Program code (e.g., CS101)
   - **Name**: Full program name
   - **Description**: Program overview
   - **Department**: Select department
   - **Duration**: Years to complete
   - **Credits Required**: Total credits needed
4. Click **Save**

#### Manage Courses

1. Select program
2. Click **Courses** tab
3. Add/Edit courses for the program

### 3. Courses

#### Add Course

1. Click **Courses** in sidebar
2. Click **+ Add Course**
3. Enter:
   - **Code**: Course code (CS101)
   - **Title**: Course name
   - **Description**: Course overview
   - **Credits**: Credit hours
   - **Hours/Week**: Contact hours
   - **Program**: Assigned program
   - **Is Lab**: Toggle if lab course
4. Click **Save**

### 4. Sections

#### Create Section

1. Click **Sections** in sidebar
2. Click **+ Add Section**
3. Fill in:
   - **Code**: Section identifier (CS101-A)
   - **Name**: Section name
   - **Program**: Select program
   - **Year Level**: 1, 2, 3, or 4
   - **Capacity**: Maximum students
4. Click **Save**

### 5. Rooms & Buildings

#### Create Building

1. Click **Buildings** in sidebar
2. Click **+ Add Building**
3. Enter building details
4. Click **Save**

#### Add Room

1. Click **Rooms** in sidebar
2. Click **+ Add Room**
3. Fill in:
   - **Code**: Room number/code
   - **Name**: Room name
   - **Building**: Select building
   - **Floor**: Floor number
   - **Capacity**: Seating capacity
   - **Type**: Classroom/Lab/etc
   - **Amenities**: Projector, A/C, etc.
4. Click **Save**

### 6. Scheduling

#### Auto-Generate Schedule

1. Click **Schedules** in sidebar
2. Click **Generate Schedule**
3. Select:
   - **Semester**: Target semester
   - **Strategy**: Optimization approach
     - Balanced: Even distribution
     - Compact: Minimize gaps
     - Instructor-Preferred: Follow preferences
4. Click **Generate**
5. System creates schedules automatically

#### Manual Schedule Entry

1. Click **Schedules** in sidebar
2. Click **+ Add Schedule**
3. Enter:
   - **Section**: Select student section
   - **Course**: Select course
   - **Instructor**: Select instructor
   - **Room**: Select room
   - **Day**: Day of week
   - **Time**: Start and end time
4. Click **Save**

#### Drag & Drop Rescheduling

1. View schedule in calendar
2. Click and drag class slot
3. Drop at new time/day
4. Confirm changes
5. System checks for conflicts

### 7. Conflict Detection

#### View Conflicts

1. Click **Conflicts** in sidebar
2. See all detected conflicts with:
   - **Type**: Conflict category
   - **Description**: Details
   - **Status**: Resolved/Unresolved

#### Resolve Conflicts

1. Select conflict
2. View **AI Suggestions** for resolution
3. Choose suggested fix or manual resolution
4. Apply change
5. System updates schedule

#### Conflict Types

- **Instructor Overlap**: Same instructor in two places
- **Room Conflict**: Room double-booked
- **Section Overlap**: Same students in two classes
- **Overload**: Instructor exceeds max hours
- **Capacity**: Class exceeds room capacity

### 8. Reports

#### Generate Reports

1. Click **Reports** in sidebar
2. Select report type:
   - **Teaching Load**: Instructor workload
   - **Room Utilization**: Room usage stats
   - **Instructor Schedule**: Individual schedules
   - **Student Timetable**: Class schedules
   - **Conflict Report**: Issues found
3. Select semester/filters
4. Click **Generate**

#### Export Reports

1. After generating report
2. Click **Download** button
3. Choose format:
   - **PDF**: Print-friendly
   - **Excel**: Editable spreadsheet
   - **CSV**: Data format
4. File downloads to computer

### 9. Settings

#### System Settings

1. Click **Settings** in sidebar
2. Configure:
   - **Working Hours**: Start/end time
   - **Breaks**: Lunch, tea breaks
   - **Holidays**: Non-working days
   - **Default Semester**: Current semester

#### User Preferences

1. Click profile icon (top right)
2. Click **Preferences**
3. Set:
   - **Theme**: Light/Dark mode
   - **Language**: Interface language
   - **Notifications**: Alert preferences
   - **Sidebar**: Auto/Manual collapse

## Advanced Features

### AI Schedule Optimization

1. Click **Schedules**
2. Click **AI Optimizer**
3. AI analyzes and suggests improvements:
   - Reduce conflicts
   - Balance workload
   - Optimize room usage
4. Review suggestions
5. Apply recommended changes

### Offline Mode

#### Enable Offline

1. Go to **Settings**
2. Toggle **Offline Mode**
3. System syncs all data locally
4. Application works without internet

#### Offline Limitations

- Cannot auto-generate schedules
- Cannot access AI features
- Cannot send reports
- All changes sync when online

### Bulk Operations

#### Import Data

1. Click **Tools** > **Import**
2. Select file (CSV/Excel)
3. Map columns to fields
4. Preview data
5. Click **Import**

#### Export Data

1. Click **Tools** > **Export**
2. Select what to export
3. Choose format
4. Download file

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl + S` | Save |
| `Ctrl + D` | Delete |
| `Ctrl + Z` | Undo |
| `Ctrl + Y` | Redo |
| `Ctrl + F` | Search |
| `Ctrl + P` | Print |
| `Esc` | Close dialog |
| `Tab` | Next field |
| `Shift + Tab` | Previous field |

## Tips & Tricks

### Efficiency

1. **Use favorites**: Star frequently used items
2. **Save filters**: Save custom search filters
3. **Templates**: Create schedule templates
4. **Bulk operations**: Import/export data
5. **Shortcuts**: Use keyboard shortcuts

### Best Practices

1. **Regular backups**: Export data weekly
2. **Check conflicts**: Run conflict detection regularly
3. **Balance loads**: Use AI optimizer monthly
4. **Archive old**: Archive completed semesters
5. **Test changes**: Use draft status before publishing

## Troubleshooting

### Can't Login

- Verify email is correct
- Reset password if forgotten
- Check account is active
- Clear browser cache

### Schedule Won't Generate

- Verify all required data exists
- Check semester is set
- Review for obvious conflicts
- Try simpler optimization

### Data Not Syncing Offline

- Refresh page
- Clear browser cache
- Check internet connection
- Restart application

### Slow Performance

- Clear browser cache
- Close unused tabs
- Reduce filter complexity
- Try different browser

## Support

- **Email**: support@csms.local
- **Phone**: +1-XXX-XXX-XXXX
- **Documentation**: Help icon in app
- **FAQ**: csms.local/faq
