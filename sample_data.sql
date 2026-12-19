-- Sample Seed Data for AI-Driven Campus Information and Student Support System
USE campus_support_db;

-- Clear existing data (in order of dependencies)
DELETE FROM password_reset_tokens;
DELETE FROM chat_history;
DELETE FROM academic_calendar;
DELETE FROM faq;
DELETE FROM placements;
DELETE FROM courses;
DELETE FROM notices;
DELETE FROM uploaded_files;
DELETE FROM documents;
DELETE FROM admins;
DELETE FROM users;

-- 1. Seed Admin (Password: admin123, hashed using scrypt)
INSERT INTO admins (name, email, password) VALUES 
('System Admin', 'admin@college.edu', 'scrypt:32768:8:1$2LqnVyHRNUdMkool$5f05c7c910efbb3ce19117120b22e1008dae1550492b6c814a0e9d1e836f564d1f9ea74aa4e4053fcf132b7aac8cbe7501ffa5b277d863ebe5c5d3c07d06f5a6');

-- 2. Seed Student (Password: student123, hashed using scrypt)
INSERT INTO users (name, email, password, roll_number, department, profile_pic) VALUES 
('John Doe', 'student@college.edu', 'scrypt:32768:8:1$eiUnMU4iEYPhMoAZ$e197c4bb44cb8cec95b08b930eeb9168d75dc91263bcc6f806f58067ea06aa251783f99324765f7224746152094a65d47e6e84b1b7deb3a5017cfc6631e5c2a4', 'MCA202601', 'Computer Applications', 'default_avatar.png');

-- 3. Seed Courses
INSERT INTO courses (name, code, duration, eligibility, fees, curriculum) VALUES
('Master of Computer Applications', 'MCA', '2 Years', 'Passed BCA/Bachelor Degree in Computer Science Engineering or equivalent Degree. Obtained at least 50% marks in the qualifying Exam.', 120000.00, 'Semester 1: Advanced Java, DBMS, Computer Networks, Mathematical Foundations. Semester 2: Python Programming, Software Engineering, Web Technologies, Data Structures. Semester 3: Cloud Computing, Machine Learning, Mobile Application Development, Elective-I. Semester 4: Industry Project / Internship.'),
('Master of Business Administration', 'MBA', '2 Years', 'Passed Bachelor Degree of minimum 3 years duration. Obtained at least 50% marks in the qualifying Exam.', 150000.00, 'Semester 1: Management Principles, Financial Accounting, Marketing Management. Semester 2: Human Resource Management, Operations Research, Business Analytics. Semester 3: Strategic Management, Specialization Electives. Semester 4: Dissertation / Internship.'),
('Bachelor of Computer Applications', 'BCA', '3 Years', 'Passed 10+2 or equivalent examination with Mathematics/Computer Science as one of the subjects with at least 45% marks.', 60000.00, 'Year 1: Programming in C, Digital Electronics, Mathematics, Communication Skills. Year 2: OOPS with C++, Database Management, Operating Systems, Web Design. Year 3: Java Programming, Software Engineering, Computer Graphics, Live Project.'),
('Bachelor of Business Administration', 'BBA', '3 Years', 'Passed 10+2 or equivalent examination in any stream with at least 45% marks.', 55000.00, 'Year 1: Principles of Management, Business Economics, Financial Accounting. Year 2: Organizational Behavior, Marketing Management, Business Law. Year 3: Entrepreneurship, International Business, Specialization Project.'),
('Bachelor of Technology in Computer Science', 'BTECH-CSE', '4 Years', 'Passed 10+2 examination with Physics, Mathematics as compulsory subjects along with Chemistry/Computer Science with at least 50% marks.', 180000.00, 'Year 1: Engineering Physics, Chemistry, Calculus, Programming for Problem Solving. Year 2: Discrete Mathematics, Data Structures, Computer Architecture, OOPs. Year 3: Design & Analysis of Algorithms, Operating Systems, Compiler Design, AI. Year 4: Distributed Systems, Cryptography, Capstone Project.');

-- 4. Seed Notices
INSERT INTO notices (title, content, category) VALUES
('End Semester Examination Schedule - Nov 2026', 'All students of MCA, MBA, and BTech are hereby informed that the End Semester Examinations will commence from November 15, 2026. The detailed timetable has been posted on the main notice board and the college portal. Make sure to clear all outstanding fees before November 5, 2026, to receive hall tickets.', 'Academic'),
('Campus Placement Drive: TCS Digital', 'TCS is conducting a campus recruitment drive for MCA and BTech (CSE/ECE) students of the passing out batch of 2027. Registration Link: http://tcs.drive.college.edu. Role: Systems Engineer. Package: 7.0 LPA. Last date to register is October 20, 2026. Online test date will be notified soon.', 'Placements'),
('Hostel Fee Installment Notice', 'Hostel residents must deposit their second-semester hostel and mess fee of Rs. 45,000 on or before November 1, 2026. Payments can be made online via SBI Collect or through DD at the accounts desk. Late payment charges of Rs. 100 per day will apply after the deadline.', 'Hostel'),
('National Level Hackathon: CodeCraft 2026', 'Our department is organizing a National Level Hackathon "CodeCraft 2026" on November 8-9, 2026. Prizes worth Rs. 1 Lakh to be won. Themes include AI for Social Good, Blockchain, and Smart Campus. Registration is free for in-house students. Scan the QR code in the department lobby to register.', 'Events'),
('Library Extended Timings for Exams', 'In view of the upcoming semester examinations, the Central Library will remain open from 8:00 AM to 10:00 PM on all working days starting from November 1, 2026, till the end of the examinations. High-speed Wi-Fi and reference sections will be fully functional during these hours.', 'Academic');

-- 5. Seed Placements
INSERT INTO placements (company_name, drive_date, eligibility, package_lpa, details, academic_year, status) VALUES
('Tata Consultancy Services (TCS)', '2026-10-25', 'MCA / B.Tech CSE with CGPA > 6.5, No active backlogs', 7.00, 'Recruitment for Digital and Ninja profiles. Process includes Online Cognitive & Coding Test, Technical Interview, and HR Interview.', '2026-2027', 'Upcoming'),
('Infosys Ltd.', '2026-11-05', 'B.Tech / MCA / M.Tech with CGPA > 6.0', 3.60, 'Role: System Engineer. Online test followed by virtual technical and HR interviews.', '2026-2027', 'Upcoming'),
('Wipro Turbo', '2026-04-12', 'MCA, B.Tech CSE/IT with CGPA > 7.0', 6.50, 'Recruitment for Project Engineer. 15 students selected. High conversion rate.', '2025-2026', 'Completed'),
('Microsoft India', '2025-09-18', 'B.Tech CSE / MCA with CGPA > 8.5', 44.00, 'Role: Software Engineering Intern & Full-Time. 2 students from CSE and 1 from MCA selected. Package: 44 LPA.', '2025-2026', 'Completed'),
('Capgemini', '2026-11-12', 'Any graduate (BCA/BBA/MCA/MBA) with > 55% marks', 4.00, 'Analyst role. Recruitment drive open for multiple disciplines. Test includes logical, pseudo-code, and communication sections.', '2026-2027', 'Upcoming');

-- 6. Seed FAQs
INSERT INTO faq (question, answer, category) VALUES
('What are the college library timings?', 'The college Central Library is open from 9:00 AM to 6:00 PM on normal working days. During exam periods, the library extended hours are from 8:00 AM to 10:00 PM.', 'General'),
('What is the fee structure for MCA?', 'The fee for the Master of Computer Applications (MCA) course is Rs. 1,20,000 per academic year. Exam fees and hostel fees are charged separately.', 'Fees'),
('How can I contact the hostel warden?', 'The Boys Hostel Warden, Dr. R. K. Sharma, can be reached at warden.boys@college.edu or +91-9876543210. The Girls Hostel Warden, Prof. Anita Vyas, can be reached at warden.girls@college.edu or +91-9876543211.', 'Hostel'),
('What is the eligibility criteria for MCA?', 'Candidates must have passed BCA or a Bachelor Degree in Computer Science Engineering or equivalent with at least 50% marks (45% for reserved categories) in the qualifying examination.', 'Admissions'),
('When do the external semester examinations start?', 'The external semester examinations for the current term are scheduled to start on November 15, 2026. Timetables are available on the notices page.', 'Exams'),
('Is there a hostel facility on campus?', 'Yes, the college provides separate, fully equipped hostel facilities for both boys and girls. Facilities include 24/7 Wi-Fi, laundry, mess hall, security, and common recreational rooms.', 'Hostel'),
('What companies visit the campus for placements?', 'Major recruiters include TCS, Infosys, Wipro, Cognizant, Capgemini, Microsoft, and several regional startups. Detailed stats are available on the placements page.', 'Placements'),
('How do I apply for a duplicate hall ticket?', 'In case you lose your hall ticket, you must submit a written application to the Controller of Examinations along with a receipt of Rs. 200 paid at the accounts section.', 'Exams'),
('What is the attendance policy?', 'Students must maintain a minimum of 75% attendance in each subject to be eligible to appear for the end-semester examinations. Medical leave requests must be submitted with valid doctor certificates within 3 days of resuming college.', 'Regulations'),
('Who is the Head of the Computer Applications Department?', 'The HOD of the Computer Applications (MCA) department is Dr. S. K. Nair. His office is on the second floor of the IT block, Room 204.', 'Faculty');

-- 7. Seed Academic Calendar
INSERT INTO academic_calendar (event_name, event_date, event_type, description) VALUES
('Semester Commencement', '2026-08-01', 'Academic', 'Start of classes for the odd semester (I, III, V, VII terms). Orientation program for new students.'),
('Independence Day Holiday', '2026-08-15', 'Holiday', 'National holiday. Flag hoisting ceremony at 8:30 AM in the central ground.'),
('First Internal Assessment Exams', '2026-09-10', 'Exam', 'First unit test evaluation. Duration: 3 days. Standard class timings suspended.'),
('Mid-Semester Project Review', '2026-10-05', 'Event', 'Project review for final year MCA, BTech, and MBA students. Presentation slides and synopsis submission.'),
('Dussehra Break', '2026-10-22', 'Holiday', 'College closed for festival celebrations. Classes resume on October 25.'),
('Second Internal Assessment Exams', '2026-10-28', 'Exam', 'Second unit test evaluation. Progress report will be sent to parents.'),
('Diwali Holidays', '2026-11-01', 'Holiday', 'College closed for Diwali festival. Reopens on November 6.'),
('End Semester Practical Exams', '2026-11-10', 'Exam', 'Lab examinations, viva-voce, and internal evaluations.'),
('End Semester Written Examinations', '2026-11-15', 'Exam', 'Commencement of theory board examinations.'),
('Winter Vacation Start', '2026-12-15', 'Holiday', 'Winter breaks for students. Offices remain functional.');

-- Synchronize user_id and password_hash columns for seeded student accounts
UPDATE users SET user_id = id, password_hash = password WHERE user_id IS NULL;
