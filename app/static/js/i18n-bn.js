/* ==========================================================================
   Full-Application Bengali (বাংলা) Localization Engine
   Translates static and dynamic UI text, options, placeholders, and titles
   when the application language is set to Bengali.
   ========================================================================== */
(function () {
  if (document.documentElement.getAttribute('data-app-lang') !== 'Bengali') return;

  const PHRASES = {
    // Navigation & Theme
    "Home": "হোম",
    "History": "ইতিহাস",
    "Alerts": "সতর্কতা",
    "Projects": "প্রজেক্টস",
    "Exit": "প্রস্থান",
    "Dark mode": "ডার্ক মোড",
    "Light mode": "লাইট মোড",
    "No overdue project deadlines.": "কোনো মেয়াদোত্তীর্ণ প্রজেক্ট নেই।",
    "New expense": "নতুন খরচ",

    // Auth / Login
    "Sign in": "সাইন ইন",
    "Welcome back": "স্বাগতম",
    "Sign in to manage your enterprise.": "আপনার প্রতিষ্ঠান পরিচালনা করতে সাইন ইন করুন।",
    "Sign in to manage Sani Construction.": "সানি কনস্ট্রাকশন পরিচালনা করতে সাইন ইন করুন।",
    "Username or email": "ইউজারনেম বা ইমেইল",
    "Password": "পাসওয়ার্ড",
    "Keep me signed in": "আমাকে সাইন ইন রাখুন",
    "Expense Management": "খরচ ও হিসাব ব্যবস্থাপনা",

    // Dashboard
    "YOUR WORKSPACE": "আপনার ওয়ার্কস্পেস",
    "GOOD TO SEE YOU": "স্বাগতম",
    "What would you like": "আজ আপনি কোন কাজটি",
    "to manage today?": "পরিচালনা করতে চান?",
    "Your workspace": "আপনার ওয়ার্কস্পেস",
    "9 modules": "৯টি মডিউল",
    "Expense": "খরচ (Expense)",
    "Log a transaction": "দৈনিক খরচ এন্ট্রি করুন",
    "Labour": "শ্রমিক (Labour)",
    "Manage your team": "কর্মী ও মজুরি ব্যবস্থাপনা",
    "Attendance": "হাজিরা (Attendance)",
    "Record work time": "কাজের সময় ও উপস্থিতি",
    "Sales": "বিক্রয় (Sales)",
    "Quotes and invoices": "কোটেশন ও ইনভয়েস",
    "Purchase": "ক্রয় (Purchase)",
    "Supplier bills and GST input": "সাপ্লায়ার বিল ও জিএসটি",
    "GST": "জিএসটি (GST)",
    "Returns, ledgers, exports": "রিটার্ন, লেজার ও রিপোর্ট",
    "Project delivery": "প্রজেক্ট ও কাজের অগ্রগতি",
    "Accounting": "অ্যাকাউন্টিং",
    "Financial control centre": "আর্থিক নিয়ন্ত্রণ কেন্দ্র",
    "Settings": "সেটিংস",
    "Company configuration": "কোম্পানি কনফিগারেশন",
    "Open": "খুলুন",
    "Explore": "দেখুন",
    "Manage": "পরিচালনা",
    "Track": "ট্র্যাক করুন",
    "View": "দেখুন",
    "Review": "পর্যালোচনা",
    "Configure": "সেটিংস",

    // Expenses Module
    "QUICK ENTRY": "দ্রুত এন্ট্রি",
    "Add expense": "খরচ যোগ করুন",
    "Fast daily logging": "দ্রুত দৈনিক হিসাব এন্ট্রি",
    "Select a type, enter the details, and save.": "খরচের ধরন নির্বাচন করুন, বিবরণ দিন এবং সেভ করুন।",
    "Expense type": "খরচের ধরন",
    "Choose an expense type": "খরচের ধরন নির্বাচন করুন",
    "Choose a type above to reveal only the fields you need.": "প্রয়োজনীয় ঘরগুলো দেখতে উপরে একটি খরচের ধরন নির্বাচন করুন।",
    "Amount": "পরিমাণ (টাকা)",
    "Date": "তারিখ",
    "Save expense": "খরচ সেভ করুন",
    "Saving…": "সেভ হচ্ছে…",
    "Select an option": "একটি বিকল্প নির্বাচন করুন",
    "Skip / no project": "প্রজেক্ট ছাড়া / বাদ দিন",
    "Office Tiffin": "অফিস টিফিন",
    "Material Purchase": "ম্যাটেরিয়াল ক্রয়",
    "Labour Advance": "শ্রমিক অগ্রিম (Advance)",
    "Home Expense": "বাড়ির খরচ",
    "Credit Sale": "বাকি বিক্রয় (Credit Sale)",
    "Business Expense": "ব্যবসায়িক খরচ",
    "Donation": "অনুদান / চাঁদা",
    "Tools / Assets Purchase": "যন্ত্রপাতি / সম্পদ ক্রয়",
    "Labour Tiffin and Lunch": "শ্রমিক টিফিন ও দুপুরের খাবার",
    "Personal Expense": "ব্যক্তিগত খরচ",
    "Supplier name": "সাপ্লায়ারের নাম",
    "Supplier": "সাপ্লায়ার",
    "Product name": "পণ্যের নাম",
    "Product / material": "পণ্য / ম্যাটেরিয়াল",
    "Material name": "ম্যাটেরিয়ালের নাম",
    "Tool / asset name": "যন্ত্রপাতি / সম্পদের নাম",
    "Recipient name": "প্রাপকের নাম",
    "Recipient / organisation": "প্রাপক / সংস্থা",
    "Customer name": "গ্রাহকের নাম",
    "Purpose": "কারণ / বিবরণ",
    "Description": "বিবরণ",
    "Payment type": "পেমেন্টের ধরন",
    "Subcategory": "উপ-বিভাগ",
    "Project": "প্রজেক্ট",
    "YOUR RECORDS": "আপনার রেকর্ডসমূহ",
    "Expense history": "খরচের ইতিহাস",
    "Credit sales": "বাকি বিক্রয়",
    "Filtered spending": "মোট খরচের পরিমাণ",
    "Credit sales are kept separate": "বাকি বিক্রয় আলাদাভাবে রাখা হয়েছে",
    "Search transactions": "লেনদেন খুঁজুন",
    "All types": "সব ধরন",
    "Apply date range": "তারিখ প্রয়োগ করুন",
    "No expenses match these filters.": "এই ফিল্টারে কোনো খরচ পাওয়া যায়নি।",
    "Expense entry": "খরচ এন্ট্রি",
    "Previous": "পূর্ববর্তী",
    "Next": "পরবর্তী",

    // Labour Module
    "TEAM DIRECTORY": "কর্মী তালিকা",
    "Total labour": "মোট শ্রমিক",
    "Add labour": "নতুন শ্রমিক যোগ করুন",
    "Search employee ID or name": "কর্মী আইডি বা নাম দিয়ে খুঁজুন",
    "Search": "খুঁজুন",
    "Accounts": "হিসাব (Accounts)",
    "Delete": "মুছুন",
    "No labour records found. Add your first team member.": "কোনো শ্রমিকের তথ্য পাওয়া যায়নি। প্রথম কর্মী যোগ করুন।",
    "UPDATE PROFILE": "প্রোফাইল আপডেট",
    "Edit labour": "শ্রমিকের তথ্য সম্পাদনা",
    "Employee ID": "কর্মী আইডি (Employee ID)",
    "Name": "নাম",
    "Enter full name": "পুরো নাম লিখুন",
    "Wages type": "মজুরির ধরন",
    "Choose wages type": "মজুরির ধরন নির্বাচন করুন",
    "Daily": "দৈনিক (Daily)",
    "Monthly": "মাসিক (Monthly)",
    "Daily wages": "দৈনিক মজুরি",
    "Monthly wages": "মাসিক মজুরি",
    "Not set wages": "মজুরি নির্ধারিত নয়",
    "Wages": "মজুরির পরিমাণ",
    "Daily wages are used for payable working days. Monthly wages are stored as the fixed monthly amount.": "দৈনিক মজুরি কাজের দিনের হিসেবে গণনা হয়। মাসিক মজুরি নির্দিষ্ট মাসিক পরিমাণ হিসেবে জমা থাকে।",
    "Cancel": "বাতিল",
    "Save labour": "শ্রমিক সেভ করুন",
    "EMPLOYEE PROFILE": "কর্মী প্রোফাইল",
    "Labour details": "শ্রমিকের বিস্তারিত তথ্য",
    "Upload labour image": "শ্রমিকের ছবি আপলোড করুন",
    "Change labour image": "শ্রমিকের ছবি পরিবর্তন করুন",
    "Labour image": "শ্রমিকের ছবি (Labour Image)",
    "Address": "ঠিকানা (Address)",
    "Enter labour address (village, P.O., district)": "শ্রমিকের ঠিকানা লিখুন (গ্রাম, ডাকঘর, জেলা)",
    "Active": "সক্রিয়",
    "Delete labour": "শ্রমিক মুছে ফেলুন",
    "Back to labour list": "শ্রমিক তালিকায় ফিরে যান",
    "Advance": "অগ্রিম (Advance)",
    "Payment": "পেমেন্ট (Payment)",
    "Note": "নোট / বিবরণ",

    // Attendance Module
    "WORKFORCE ATTENDANCE": "কর্মীদের উপস্থিতি ও হাজিরা",
    "ATTENDANCE": "হাজিরা",
    "Attendance Calendar": "হাজিরা ক্যালেন্ডার",
    "Choose a date": "তারিখ নির্বাচন করুন",
    "Days Logged": "হাজিরা দিন",
    "Check-ins": "মোট উপস্থিতি",
    "Active Team": "সক্রিয় কর্মী",
    "Overtime": "ওভারটাইম",
    "TODAY": "আজ",
    "Today": "আজ",
    "Recorded (Staff Count)": "রেকর্ডকৃত (কর্মী সংখ্যা)",
    "Sunday": "রবিবার",
    "All Records": "সব রেকর্ড",
    "Mon": "সোম",
    "Tue": "মঙ্গল",
    "Wed": "বুধ",
    "Thu": "বৃহঃ",
    "Fri": "শুক্র",
    "Sat": "শনি",
    "Sun": "রবি",
    "Select a project": "একটি প্রজেক্ট নির্বাচন করুন",
    "Choose project": "প্রজেক্ট নির্বাচন করুন",
    "Single day": "এক দিন",
    "Date range": "তারিখের পরিসর",
    "Total": "মোট",
    "Present": "উপস্থিত",
    "Absent": "অনুপস্থিত",
    "Cost": "মোট খরচ",
    "Full Day": "পূর্ণ দিন (Full Day)",
    "Half Day": "অর্ধ দিন (Half Day)",
    "Double Day": "ডাবল ডিউটি (Double Day)",
    "One and Half Day": "দেড় দিন (1.5 Day)",
    "1 Hour": "১ ঘণ্টা",
    "2 Hours": "২ ঘণ্টা",
    "3 Hours": "৩ ঘণ্টা",
    "5 Hours": "৫ ঘণ্টা",
    "6 Hours": "৬ ঘণ্টা",
    "7 Hours": "৭ ঘণ্টা",
    "None": "নেই",
    "Save attendance": "হাজিরা সেভ করুন",
    "Attendance records": "হাজিরা রেকর্ডসমূহ",

    // Sales, Purchases & GST
    "SALES WORKSPACE": "বিক্রয় ওয়ার্কস্পেস",
    "Customer or document no.": "গ্রাহক বা নথি নম্বর",
    "Customer": "গ্রাহক",
    "All customers": "সব গ্রাহক",
    "Document": "নথির ধরন",
    "All documents": "সব নথি",
    "Quotations": "কোটেশনসমূহ",
    "Sales orders": "সেলস অর্ডার",
    "Invoices": "ইনভয়েসসমূহ",
    "Status": "অবস্থা (Status)",
    "All statuses": "সব অবস্থা",
    "Draft": "খসড়া (Draft)",
    "Rejected": "বাতিল (Rejected)",
    "Invoiced": "ইনভয়েসকৃত",
    "Confirmed": "নিশ্চিতকৃত",
    "Issued": "ইস্যুকৃত",
    "Paid": "পরিশোধিত (Paid)",
    "Period": "সময়কাল",
    "All time": "সব সময়",
    "This week": "এই সপ্তাহ",
    "This month": "এই মাস",
    "Custom range": "নির্দিষ্ট তারিখ",
    "From": "শুরু তারিখ",
    "To": "শেষ তারিখ",
    "Apply dates": "তারিখ প্রয়োগ করুন",
    "Quote to cash": "কোটেশন থেকে পেমেন্ট",
    "Turn opportunities into revenue.": "ব্যবসায়িক সুযোগকে আয়ে পরিণত করুন।",
    "Create polished quotations, track customer decisions, and issue invoices from one focused workspace.": "আকর্ষণীয় কোটেশন তৈরি করুন, গ্রাহকের অর্ডার ট্র্যাক করুন এবং এক জায়গা থেকেই ইনভয়েস ইস্যু করুন।",
    "Simple workflow": "সহজ কার্যপ্রণালী",
    "Invoice-ready": "ইনভয়েস প্রস্তুত",
    "Ready to bill": "বিলিংয়ের জন্য প্রস্তুত",
    "Create quotation": "কোটেশন তৈরি করুন",
    "Total quotations": "মোট কোটেশন",
    "Awaiting action": "অপেক্ষমাণ কোটেশন",
    "Draft quotations": "খসড়া কোটেশন",
    "Invoices issued": "ইস্যুকৃত ইনভয়েস",
    "Needs no follow-up": "ফলো-আপের প্রয়োজন নেই",
    "ACTIVE PIPELINE": "চলমান কোটেশন",
    "No quotations match these filters": "এই ফিল্টারে কোনো কোটেশন পাওয়া যায়নি",
    "Try a different customer, status, or date range.": "অন্য কোনো গ্রাহক, অবস্থা বা তারিখ নির্বাচন করে দেখুন।",
    "DOCUMENTS": "নথিপত্র",
    "Recent billing": "সাম্প্রতিক বিলিং",
    "Road challan print": "রোড চালান প্রিন্ট",
    "Road Challan": "রোড চালান (Road Challan)",
    "Road Challan Print Options": "রোড চালান প্রিন্ট অপশন",
    "Challan Copy Type": "চালানের কপির ধরন",
    "Print Road Challan Now": "এখনই রোড চালান প্রিন্ট করুন",
    "Open Road Challan View": "রোড চালান ভিউ খুলুন",
    "View or save as PDF in a new tab": "নতুন ট্যাবে দেখুন বা পিডিএফ হিসেবে সেভ করুন",
    "Preview Below on This Page": "এই পেজে নিচে প্রিভিউ দেখুন",
    "Switch document preview frame to Road Challan": "ডকুমেন্ট প্রিভিউ রোড চালানে পরিবর্তন করুন",
    "Road Challan preview": "রোড চালান প্রিভিউ",
    "Tax invoice preview": "ট্যাক্স ইনভয়েস প্রিভিউ",
    "Open full preview": "সম্পূর্ণ প্রিভিউ খুলুন",
    "Print invoice": "ইনভয়েস প্রিন্ট করুন",
    "Print quotation": "কোটেশন প্রিন্ট করুন",
    "Items": "আইটেমসমূহ",
    "Item / service": "আইটেম / কাজের বিবরণ",
    "Item or service": "আইটেম বা সার্ভিসের নাম",
    "HSN / SAC": "এইচএসএন / এসএসি (HSN)",
    "HSN/SAC": "এইচএসএন/এসএসি",
    "Optional HSN": "ঐচ্ছিক HSN কোড",
    "Qty": "পরিমাণ (Qty)",
    "Unit": "একক (Unit)",
    "Unit price": "একক মূল্য",
    "Total": "মোট",
    "Add item": "নতুন আইটেম যোগ করুন",
    "Remove item": "আইটেম মুছুন",

    // Projects Module
    "PROJECT MANAGEMENT": "প্রজেক্ট ব্যবস্থাপনা",
    "Add project": "নতুন প্রজেক্ট যোগ করুন",
    "Edit project": "প্রজেক্ট সম্পাদনা",
    "Project number": "প্রজেক্ট নম্বর",
    "Project name": "প্রজেক্টের নাম",
    "Leave empty to use project number": "খালি রাখলে প্রজেক্ট নম্বর ব্যবহৃত হবে",
    "Location": "অবস্থান (Location)",
    "State": "রাজ্য (State)",
    "Area": "এলাকা (Area)",
    "Village, town, locality or area": "গ্রাম, শহর বা এলাকার নাম",
    "Estimated Required Days to Complete": "সম্পন্ন করতে আনুমানিক প্রয়োজনীয় দিন",
    "Work starting date": "কাজ শুরুর তারিখ",
    "Project capacity (KG)": "প্রজেক্ট ক্যাপাসিটি (কেজি)",
    "Not Started": "শুরু হয়নি",
    "Running": "চলমান (Running)",
    "Completed": "সম্পন্ন (Completed)",
    "Hold": "স্থগিত (Hold)",
    "Save project": "প্রজেক্ট সেভ করুন",

    // Accounting Module
    "FINANCE CONTROL CENTRE": "আর্থিক নিয়ন্ত্রণ কেন্দ্র",
    "Know where every rupee goes.": "প্রতিটি টাকার সঠিক হিসাব রাখুন।",
    "Track income, operating costs, and outstanding customer balances from one reliable view.": "আয়, পরিচালন ব্যয় এবং গ্রাহকের বকেয়া হিসাব এক নজরে ট্র্যাক করুন।",
    "Source": "উৎস",
    "All activity": "সব লেনদেন",
    "Expenses": "খরচসমূহ",
    "Labour payments": "শ্রমিক পেমেন্ট",
    "Expense category": "খরচের বিভাগ",
    "All categories": "সব বিভাগ",
    "Invoice status": "ইনভয়েস অবস্থা",
    "All invoice statuses": "সব ইনভয়েস অবস্থা",
    "Purchases": "ক্রয়সমূহ",
    "Total income": "মোট আয়",
    "Invoices + credit sales": "ইনভয়েস + বাকি বিক্রয়",
    "Total expenses": "মোট খরচ",
    "Net position": "নিট অবস্থান",
    "Positive cash movement": "ইতিবাচক নগদ প্রবাহ",
    "Review spending": "খরচ পর্যালোচনা করুন",
    "Receivables": "পাওনা (Receivables)",
    "Unpaid invoices": "অপরিশোধিত ইনভয়েস",
    "PAYMENT DESK": "পেমেন্ট ডেস্ক",
    "Outstanding invoices": "বকেয়া ইনভয়েসসমূহ",
    "Due date": "পরিশোধের শেষ তারিখ",
    "Not set": "নির্ধারিত নয়",
    "Accept payment": "পেমেন্ট গ্রহণ করুন",
    "All invoices are paid. No action is waiting.": "সব ইনভয়েস পরিশোধিত। কোনো বকেয়া নেই।",
    "SPENDING MIX": "খরচের বিভাজন",
    "Expenses by category": "বিভাগ অনুযায়ী খরচ",
    "View all": "সব দেখুন",
    "No expenses recorded for this period.": "এই সময়ের মধ্যে কোনো খরচ রেকর্ড করা হয়নি।",
    "INCOME SOURCES": "আয়ের উৎস",
    "Revenue overview": "আয়ের সারসংক্ষেপ",
    "Open sales": "বিক্রয় খুলুন",
    "Recognised income": "মোট স্বীকৃত আয়",
    "Income is based on issued invoices and recorded credit sales within the selected period.": "নির্বাচিত সময়ের মধ্যে ইস্যুকৃত ইনভয়েস এবং বাকি বিক্রয়ের ওপর ভিত্তি করে আয় গণনা করা হয়েছে।",
    "AUDIT TRAIL": "অডিট ট্রেইল",
    "Recent ledger activity": "সাম্প্রতিক লেজার লেনদেন",
    "Entry": "এন্ট্রি",
    "Party / reference": "পার্টি / রেফারেন্স",
    "No ledger activity for this period.": "এই সময়ের মধ্যে কোনো লেজার লেনদেন নেই।",
    "Record expense": "খরচ রেকর্ড করুন",
    "RECEIVE PAYMENT": "পেমেন্ট গ্রহণ",
    "Confirm payment received": "পেমেন্ট প্রাপ্তি নিশ্চিত করুন",
    "Amount received": "প্রাপ্ত পরিমাণ",
    "Confirm payment": "পেমেন্ট নিশ্চিত করুন",

    // Settings Module
    "GLOBAL CONFIGURATION": "গ্লোবাল কনফিগারেশন",
    "Company settings": "কোম্পানি সেটিংস",
    "No company configured": "কোনো কোম্পানি কনফিগার করা হয়নি",
    "Company profile": "কোম্পানি প্রোফাইল",
    "Country": "দেশ",
    "Currency": "মুদ্রা (Currency)",
    "Timezone": "টাইমজোন",
    "Language": "ভাষা (Language)",
    "Financial year": "অর্থবছর",
    "Apr – Mar": "এপ্রিল – মার্চ",
    "Language Setting": "ভাষা সেটিং (Language Setting)",
    "Choose application display language (Default: English)": "অ্যাপ্লিকেশনের প্রদর্শনের ভাষা নির্বাচন করুন (ডিফল্ট: ইংরেজি)",
    "Company Information": "কোম্পানির তথ্য",
    "Business identity and registration": "ব্যবসায়িক পরিচয় ও নিবন্ধন",
    "Address & Contact": "ঠিকানা ও যোগাযোগ",
    "Address, phone and email": "ঠিকানা, ফোন এবং ইমেইল",
    "Country & Currency": "দেশ ও মুদ্রা",
    "Currency, timezone and regional formats": "মুদ্রা, টাইমজোন এবং আঞ্চলিক ফরম্যাট",
    "Tax & GST Configuration": "ট্যাক্স ও জিএসটি কনফিগারেশন",
    "GSTIN, PAN and tax preferences": "জিএসটিআইএন, প্যান এবং ট্যাক্স সেটিংস",
    "Bank Accounts": "ব্যাংক অ্যাকাউন্ট",
    "Payment and bank details": "পেমেন্ট এবং ব্যাংক বিবরণ",
    "Quotation & Invoices": "কোটেশন ও ইনভয়েস",
    "Document numbering and templates": "নথির নম্বর এবং টেমপ্লেট",
    "Branding": "ব্র্যান্ডিং",
    "Logo, document colors and footer": "লোগো, রঙ এবং ফুটার",
    "User profile": "ইউজার প্রোফাইল",
    "Photo, username, email, and password": "ছবি, ইউজারনেম, ইমেইল এবং পাসওয়ার্ড",
    "ADMINISTRATION": "প্রশাসন",
    "Edit company settings": "কোম্পানি সেটিংস সম্পাদনা",
    "Company information": "কোম্পানির তথ্য",
    "Company name": "কোম্পানির নাম",
    "Legal business name": "আইনি ব্যবসায়িক নাম",
    "Business type": "ব্যবসার ধরন",
    "Proprietorship": "প্রোপ্রাইটরশিপ (Proprietorship)",
    "Partnership": "পার্টনারশিপ (Partnership)",
    "LLP": "এলএলপি (LLP)",
    "Private Limited": "প্রাইভেট লিমিটেড",
    "Public Limited": "পাবলিক লিমিটেড",
    "Other": "অন্যান্য",
    "Company logo": "কোম্পানির লোগো",
    "Website": "ওয়েবসাইট",
    "Business description": "ব্যবসার বিবরণ",
    "Address & contact": "ঠিকানা ও যোগাযোগ",
    "Address line 1": "ঠিকানা লাইন ১",
    "Address line 2": "ঠিকানা লাইন ২",
    "City": "শহর",
    "District": "জেলা",
    "State code": "রাজ্য কোড",
    "PIN code": "পিন কোড",
    "Phone": "ফোন নম্বর",
    "Alternate phone": "বিকল্প ফোন নম্বর",
    "Business email": "ব্যবসায়িক ইমেইল",
    "Country, currency & regional": "দেশ, মুদ্রা ও আঞ্চলিক সেটিংস",
    "Date format": "তারিখের ফরম্যাট",
    "Payment method": "পেমেন্ট পদ্ধতি",
    "Cash": "নগদ (Cash)",
    "Bank Transfer": "ব্যাংক ট্রান্সফার",
    "UPI": "ইউপিআই (UPI)",
    "Cheque": "চেক (Cheque)",
    "Card": "কার্ড (Card)",
    "Invoice due days": "ইনভয়েস পরিশোধের মেয়াদ (দিন)",
    "Tax & GST": "ট্যাক্স ও জিএসটি",
    "GST registered": "জিএসটি নিবন্ধিত",
    "GSTIN": "জিএসটিআইএন (GSTIN)",
    "PAN": "প্যান (PAN)",
    "Registration type": "নিবন্ধনের ধরন",
    "Regular": "রেগুলার (Regular)",
    "Composition": "কম্পোজিশন (Composition)",
    "Unregistered": "অনিবন্ধিত (Unregistered)",
    "Default sales GST %": "ডিফল্ট বিক্রয় জিএসটি %",
    "Default purchase GST %": "ডিফল্ট ক্রয় জিএসটি %",
    "Bank & documents": "ব্যাংক ও নথিপত্র",
    "Bank name": "ব্যাংকের নাম",
    "Account holder": "অ্যাকাউন্ট হোল্ডারের নাম",
    "Account number": "অ্যাকাউন্ট নম্বর",
    "IFSC code": "আইএফএসসি কোড (IFSC)",
    "Branch name": "শাখার নাম",
    "Quotation prefix": "কোটেশন প্রিফিক্স",
    "Invoice prefix": "ইনভয়েস প্রিফিক্স",
    "Bill prefix": "বিল প্রিফিক্স",
    "Save changes": "পরিবর্তন সেভ করুন",
    "India": "ভারত (India)"
  };

  // Build case-insensitive lookup map
  const LOWER_MAP = new Map();
  Object.keys(PHRASES).forEach((k) => {
    LOWER_MAP.set(k.toLowerCase(), PHRASES[k]);
  });

  const MONTHS_BN = {
    "January": "জানুয়ারি", "February": "ফেব্রুয়ারি", "March": "মার্চ",
    "April": "এপ্রিল", "May": "মে", "June": "জুন",
    "July": "জুলাই", "August": "আগস্ট", "September": "সেপ্টেম্বর",
    "October": "অক্টোবর", "November": "নভেম্বর", "December": "ডিসেম্বর",
    "Jan": "জানু", "Feb": "ফেব্রু", "Mar": "মার্চ", "Apr": "এপ্রিল",
    "Jun": "জুন", "Jul": "জুলাই", "Aug": "আগস্ট", "Sep": "সেপ্টে",
    "Oct": "অক্টো", "Nov": "নভে", "Dec": "ডিসে"
  };

  function translateText(raw) {
    if (!raw) return raw;
    const trimmed = raw.replace(/\s+/g, ' ').trim();
    if (!trimmed) return raw;

    // 1. Direct match
    if (PHRASES[trimmed]) {
      return raw.replace(trimmed, PHRASES[trimmed]);
    }
    const lower = trimmed.toLowerCase();
    if (LOWER_MAP.has(lower)) {
      return raw.replace(trimmed, LOWER_MAP.get(lower));
    }

    // 2. Dynamic pattern matches
    let out = trimmed;

    // "{{ company }} · every rupee, clear"
    if (out.includes('· every rupee, clear')) {
      out = out.replace('· every rupee, clear', '· প্রতিটি টাকার স্বচ্ছ হিসাব');
      return out;
    }
    // "Sign in to manage X."
    const signInMatch = out.match(/^Sign in to manage (.+)\.$/i);
    if (signInMatch) {
      return `${signInMatch[1]} পরিচালনা করতে সাইন ইন করুন।`;
    }
    // "X staff"
    const staffMatch = out.match(/^(\d+)\s*staff$/i);
    if (staffMatch) {
      return `${staffMatch[1]} জন কর্মী`;
    }
    // "X✓ TODAY"
    const todayRecMatch = out.match(/^(\d+)✓\s*TODAY$/i);
    if (todayRecMatch) {
      return `${todayRecMatch[1]}✓ আজ`;
    }
    // "Mark Today (28 Nov)"
    const markTodayMatch = out.match(/^Mark Today \((.+)\)$/i);
    if (markTodayMatch) {
      let d = markTodayMatch[1];
      Object.keys(MONTHS_BN).forEach((m) => { d = d.replace(m, MONTHS_BN[m]); });
      return `আজকের হাজিরা (${d})`;
    }
    // "2026 SCHEDULE"
    const schedMatch = out.match(/^(\d{4})\s+SCHEDULE$/i);
    if (schedMatch) {
      return `${schedMatch[1]} সময়সূচী`;
    }
    // "Month Year" e.g. "November 2026"
    const monthYearMatch = out.match(/^([A-Za-z]+)\s+(\d{4})$/);
    if (monthYearMatch && MONTHS_BN[monthYearMatch[1]]) {
      return `${MONTHS_BN[monthYearMatch[1]]} ${monthYearMatch[2]}`;
    }
    // "Page X of Y"
    const pageMatch = out.match(/^Page\s+(\d+)\s+of\s+(\d+)$/i);
    if (pageMatch) {
      return `পৃষ্ঠা ${pageMatch[1]} / ${pageMatch[2]}`;
    }
    // "X hour(s)"
    const hourMatch = out.match(/^(\d+)\s+hours?$/i);
    if (hourMatch) {
      return `${hourMatch[1]} ঘণ্টা`;
    }
    // "X invoices / items / documents / recorded entries / awaiting payment"
    const countPatterns = [
      [/^(\d+)\s+invoices?$/i, '$1 টি ইনভয়েস'],
      [/^(\d+)\s+items?$/i, '$1 টি আইটেম'],
      [/^Item\s+(\d+)$/i, 'আইটেম $1'],
      [/^(\d+)\s+documents?$/i, '$1 টি নথি'],
      [/^(\d+)\s+recorded entries$/i, '$1 টি রেকর্ডকৃত এন্ট্রি'],
      [/^(\d+)\s+awaiting payment$/i, '$1 টি পেমেন্ট বাকি'],
      [/^Enter\s+(.+)$/i, '$1 লিখুন'],
      [/^Search\s+(.+)\s+states$/i, '$1 রাজ্য খুঁজুন']
    ];
    for (const [regex, repl] of countPatterns) {
      if (regex.test(out)) {
        return out.replace(regex, repl);
      }
    }

    // Compound middle-dot strings like "Proprietorship · Kolkata" or "SC001 · Daily"
    if (out.includes(' · ')) {
      const parts = out.split(' · ').map((p) => {
        const pt = p.trim();
        return PHRASES[pt] || LOWER_MAP.get(pt.toLowerCase()) || pt;
      });
      return parts.join(' · ');
    }

    return raw;
  }

  function translateRoot(root) {
    if (!root) return;

    // Preserve option values before translating option display labels
    root.querySelectorAll && root.querySelectorAll('select:not([data-no-i18n]) option').forEach((opt) => {
      if (!opt.hasAttribute('value')) {
        opt.setAttribute('value', opt.textContent.trim());
      }
    });

    // Translate placeholders, titles, and aria-labels
    root.querySelectorAll && root.querySelectorAll('[placeholder], [title], [aria-label]').forEach((el) => {
      if (el.closest('[data-no-i18n]')) return;
      ['placeholder', 'title', 'aria-label'].forEach((attr) => {
        const val = el.getAttribute(attr);
        if (val) {
          const tr = translateText(val);
          if (tr !== val) el.setAttribute(attr, tr);
        }
      });
    });

    // Walk all text nodes
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        const parent = node.parentElement;
        if (!parent) return NodeFilter.FILTER_REJECT;
        const tag = parent.tagName;
        if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'NOSCRIPT' || tag === 'TEXTAREA' || tag === 'CODE') {
          return NodeFilter.FILTER_REJECT;
        }
        if (parent.closest('[data-no-i18n]')) {
          return NodeFilter.FILTER_REJECT;
        }
        return NodeFilter.FILTER_ACCEPT;
      }
    });

    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach((node) => {
      const next = translateText(node.nodeValue);
      if (next !== node.nodeValue) {
        node.nodeValue = next;
      }
    });
  }

  // Initial translation pass
  translateRoot(document.body);
  if (document.title) {
    document.title = translateText(document.title);
  }

  // Observe dynamic DOM updates (such as dynamic expense fields or attendance table rows)
  const observer = new MutationObserver((mutations) => {
    for (const m of mutations) {
      m.addedNodes.forEach((n) => {
        if (n.nodeType === Node.ELEMENT_NODE) {
          translateRoot(n);
        } else if (n.nodeType === Node.TEXT_NODE && n.parentElement) {
          const next = translateText(n.nodeValue);
          if (next !== n.nodeValue) n.nodeValue = next;
        }
      });
    }
  });
  observer.observe(document.body, { childList: true, subtree: true });
})();
