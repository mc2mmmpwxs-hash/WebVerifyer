# WebVerifyer – Global Website Analyzer

WebVerifyer is a desktop application developed in Python that performs comprehensive security and integrity analysis of websites.  

It was created as a practical portfolio project with the goal of combining cybersecurity concepts, data extraction, and user-friendly interface design.

---

## 🚀 Features

WebVerifyer performs multiple automated checks on any website:

### 🔍 Core Analysis

- URL validation  
- Domain and IP resolution  
- HTTPS verification  
- SSL certificate validation  
- Content retrieval and analysis  

### 🧠 Data Extraction

- Email address detection  
- Phone number extraction using global prefixes  
- Social network identification  
- Detection of embedded JavaScript and JSON data  

### 🧩 Technical Inspection

- Technology stack detection (CMS, frameworks, analytics)  
- WHOIS domain information  
- robots.txt analysis  
- Detection of common internal pages  
- Broken link detection  
- HTML form security inspection  

### 📊 Security Scoring System

Each website receives a security score from **0 to 100**, based on:

- HTTPS usage  
- Presence of broken links  
- Form security issues  
- Content availability  
- Modern technology usage  

Final classifications include:

- High Security  
- Good Security  
- Moderate Security  
- Low Security  
- Critical Security  

---

## 🖥️ Desktop Interface

The application includes a graphical user interface built with Tkinter:

### Interface Features

- Multi-threaded analysis (non-blocking UI)  
- Real-time progress bar  
- Quick mode analysis  
- Selective analysis via checkboxes  
- Export results to:
  - JSON  
  - TXT  
  - HTML  
- Clipboard support (copy/paste)  
- Detailed logs  

---

## 🛠 Technologies Used

- Python 3  
- Tkinter  
- Requests  
- BeautifulSoup  
- Whois  
- Concurrent Futures  
- Regular Expressions  

---

## 📦 Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/webverifyer.git
cd webverifyer

