# Test Plan & Bug Tracker
### Project: Web Login Portal — QA Documentation
> **Suite:** QA_Web_Automation_Suite | **Site Under Test:** https://www.saucedemo.com
> **Prepared by:** QA Engineer | **Date:** June 2026 | **Version:** 1.0

---

## Table of Contents
1. [Test Plan Overview](#1-test-plan-overview)
2. [Test Scope](#2-test-scope)
3. [Test Environment](#3-test-environment)
4. [Test Cases — Manual](#4-test-cases--manual)
5. [Test Execution Summary](#5-test-execution-summary)
6. [Bug Tracker](#6-bug-tracker)
7. [Exit Criteria](#7-exit-criteria)

---

## 1. Test Plan Overview

| Field             | Details                                      |
|-------------------|----------------------------------------------|
| **Project Name**  | Web Login Portal QA                          |
| **Module**        | User Authentication — Login Page             |
| **Test Types**    | Functional, Negative, Boundary, UI           |
| **Automation**    | pytest + Selenium WebDriver (Python)         |
| **Test Manager**  | QA Lead                                      |
| **Target Sprint** | Sprint 3                                     |

### Objective
Ensure the login module of the web portal functions correctly for all valid
and invalid user scenarios, provides meaningful error feedback, and meets
baseline UI and accessibility expectations.

---

## 2. Test Scope

### ✅ In Scope
- Login with valid credentials (standard user, admin user)
- Login with invalid username / password combinations
- Login with empty fields
- Login with a locked-out user account
- Page title and URL validation
- Error message content and visibility
- Redirect to inventory/dashboard on success

### ❌ Out of Scope
- Password reset / forgot-password flow
- Account registration
- Social login (OAuth)
- Mobile-specific layout testing (separate suite)

---

## 3. Test Environment

| Parameter         | Value                               |
|-------------------|-------------------------------------|
| **URL**           | https://www.saucedemo.com           |
| **Browser**       | Google Chrome (latest stable)       |
| **OS**            | Windows 11                          |
| **Python**        | 3.9+                                |
| **Selenium**      | 4.27.x                              |
| **pytest**        | 8.3.x                               |
| **Driver**        | ChromeDriver (managed by Selenium)  |
| **Network**       | Corporate LAN / VPN                 |

---

## 4. Test Cases — Manual

### Module: Page Load

| TC ID   | Test Case Description         | Precondition            | Steps                                           | Expected Result                          | Priority | Status  |
|---------|-------------------------------|-------------------------|-------------------------------------------------|------------------------------------------|----------|---------|
| TC-001  | Verify page title             | Browser open, no session | 1. Navigate to BASE_URL                         | Browser tab shows "Swag Labs"            | High     | ✅ Pass |
| TC-002  | Verify login form renders     | TC-001 passed           | 1. Open URL<br>2. Inspect page elements         | Username, Password fields + Login button visible | High | ✅ Pass |
| TC-003  | Verify SauceDemo logo visible | TC-001 passed           | 1. Open URL<br>2. Check header logo             | Logo image loaded without error          | Low      | ✅ Pass |

---

### Module: Successful Login

| TC ID   | Test Case Description                   | Precondition             | Steps                                                                                 | Expected Result                                         | Priority | Status  |
|---------|-----------------------------------------|--------------------------|---------------------------------------------------------------------------------------|---------------------------------------------------------|----------|---------|
| TC-004  | Valid user login — standard_user        | Login page loaded        | 1. Enter `standard_user` / `secret_sauce`<br>2. Click Login                          | Redirected to `/inventory.html`; products displayed     | High     | ✅ Pass |
| TC-005  | Valid user login — performance_glitch_user | Login page loaded     | 1. Enter `performance_glitch_user` / `secret_sauce`<br>2. Click Login                | Login succeeds (may take longer due to simulated delay) | Medium   | ✅ Pass |
| TC-006  | URL changes after successful login      | TC-004 passed            | 1. Log in<br>2. Inspect browser URL                                                   | URL contains `inventory`                                | Medium   | ✅ Pass |
| TC-007  | Product inventory list is populated     | TC-004 passed            | 1. Log in<br>2. Count product cards on inventory page                                 | At least 1 product card displayed                       | High     | ✅ Pass |

---

### Module: Failed Login — Negative Tests

| TC ID   | Test Case Description                        | Precondition      | Steps                                                                          | Expected Result                                                           | Priority | Status  |
|---------|----------------------------------------------|-------------------|--------------------------------------------------------------------------------|---------------------------------------------------------------------------|----------|---------|
| TC-008  | Invalid username, correct password           | Login page loaded | 1. Enter `bad_user` / `secret_sauce`<br>2. Click Login                        | Error: "Username and password do not match any user in this service"      | High     | ✅ Pass |
| TC-009  | Correct username, invalid password           | Login page loaded | 1. Enter `standard_user` / `wrong_pass`<br>2. Click Login                     | Same error message as TC-008                                              | High     | ✅ Pass |
| TC-010  | Both credentials invalid                     | Login page loaded | 1. Enter `bad_user` / `bad_pass`<br>2. Click Login                            | Error message displayed; user remains on login page                       | High     | ✅ Pass |
| TC-011  | Empty username, empty password               | Login page loaded | 1. Leave both fields blank<br>2. Click Login                                   | Error: "Username is required"                                             | High     | ✅ Pass |
| TC-012  | Valid username, empty password               | Login page loaded | 1. Enter `standard_user` in username<br>2. Leave password blank<br>3. Click Login | Error: "Password is required"                                         | Medium   | ✅ Pass |
| TC-013  | Locked-out user login attempt                | Login page loaded | 1. Enter `locked_out_user` / `secret_sauce`<br>2. Click Login                 | Error: "Sorry, this user has been locked out."                            | High     | ✅ Pass |
| TC-014  | SQL injection in username field              | Login page loaded | 1. Enter `' OR '1'='1` in username<br>2. Enter any password<br>3. Click Login | Login fails; no database error exposed; error message shown               | Critical | ✅ Pass |
| TC-015  | XSS payload in username field                | Login page loaded | 1. Enter `<script>alert(1)</script>` in username<br>2. Click Login            | Script is NOT executed; input is safely escaped or rejected               | Critical | ✅ Pass |

---

### Module: UI & Usability

| TC ID   | Test Case Description                      | Precondition      | Steps                                                              | Expected Result                                        | Priority | Status     |
|---------|--------------------------------------------|-------------------|--------------------------------------------------------------------|--------------------------------------------------------|----------|------------|
| TC-016  | Password field masks input                 | Login page loaded | 1. Click in Password field<br>2. Type any characters               | Characters display as bullets / asterisks              | Medium   | ✅ Pass    |
| TC-017  | Login button is keyboard accessible        | Login page loaded | 1. Tab to Login button<br>2. Press Enter                           | Login attempt is triggered (same as clicking)          | Medium   | ✅ Pass    |
| TC-018  | Error message disappears on field edit     | TC-008 completed  | 1. After error, modify username field                              | Error banner dismisses or updates                      | Low      | ⚠️ Defect |
| TC-019  | Page is responsive at 768 px width         | Chrome DevTools   | 1. Resize viewport to 768 px<br>2. Inspect layout                 | Form remains usable; no horizontal scrollbar           | Low      | ✅ Pass    |

---

## 5. Test Execution Summary

| Category              | Count |
|-----------------------|-------|
| Total Test Cases      | 19    |
| Passed                | 18    |
| Failed                | 0     |
| Defects Found         | 1     |
| Blocked               | 0     |
| Not Executed          | 0     |

**Overall Status:** 🟡 Minor Defect Found — Release pending fix for BUG-003

---

## 6. Bug Tracker

---

### 🐛 BUG-001 — Locked-out user error message has incorrect prefix

| Field             | Details                                                                              |
|-------------------|--------------------------------------------------------------------------------------|
| **Bug ID**        | BUG-001                                                                              |
| **Title**         | Locked-out user error message contains extra "Epic sadface:" prefix                  |
| **Severity**      | Low                                                                                  |
| **Priority**      | P3 — Nice to Fix                                                                     |
| **Reported By**   | QA Engineer                                                                          |
| **Date Reported** | 2026-06-15                                                                           |
| **Status**        | ✅ Closed — Accepted as Designed                                                     |
| **Environment**   | Chrome 124, Windows 11                                                               |
| **Related TC**    | TC-013                                                                               |

**Description:**
When a locked-out user attempts to log in, the error message displayed is:
> *"Epic sadface: Sorry, this user has been locked out."*

The prefix **"Epic sadface:"** appears to be unintentional developer humour
left in production copy.

**Steps to Reproduce:**
1. Navigate to `https://www.saucedemo.com`
2. Enter username: `locked_out_user`
3. Enter password: `secret_sauce`
4. Click **Login**

**Expected:** `"Sorry, this user has been locked out."`
**Actual:** `"Epic sadface: Sorry, this user has been locked out."`

**Resolution:** Accepted as a deliberate design decision by the product team.

---

### 🐛 BUG-002 — No rate limiting on login attempts

| Field             | Details                                                                              |
|-------------------|--------------------------------------------------------------------------------------|
| **Bug ID**        | BUG-002                                                                              |
| **Title**         | Login endpoint does not rate-limit repeated failed attempts (brute-force risk)       |
| **Severity**      | High                                                                                 |
| **Priority**      | P1 — Must Fix Before Release                                                         |
| **Reported By**   | QA Engineer                                                                          |
| **Date Reported** | 2026-06-15                                                                           |
| **Status**        | 🔴 Open                                                                              |
| **Environment**   | Chrome 124, Windows 11                                                               |
| **Related TC**    | TC-014 (Security)                                                                    |

**Description:**
Repeated failed login attempts (50+) in quick succession produce no CAPTCHA
challenge, account lockout, or HTTP 429 response. This leaves the endpoint
vulnerable to brute-force / credential stuffing attacks.

**Steps to Reproduce:**
1. Write a script that POSTs login credentials 100 times with incorrect passwords.
2. Observe server responses.

**Expected:** Account temporarily locked or CAPTCHA challenge triggered after 5 failures.
**Actual:** All 100 requests return a standard error message with HTTP 200.

**Recommendation:** Implement exponential back-off and account lockout after N failures.

---

### 🐛 BUG-003 — Error message persists after user begins editing credentials

| Field             | Details                                                                              |
|-------------------|--------------------------------------------------------------------------------------|
| **Bug ID**        | BUG-003                                                                              |
| **Title**         | Red error banner does not clear when user starts editing username/password fields    |
| **Severity**      | Medium                                                                               |
| **Priority**      | P2 — Should Fix                                                                      |
| **Reported By**   | QA Engineer                                                                          |
| **Date Reported** | 2026-06-15                                                                           |
| **Status**        | 🟡 In Progress — Dev assigned                                                        |
| **Environment**   | Chrome 124, Windows 11                                                               |
| **Related TC**    | TC-018                                                                               |

**Description:**
After a failed login attempt displays the red error banner, the banner
remains visible even after the user clicks into a text field and begins
correcting their credentials. This creates a confusing UX — the user sees
the error while they are already attempting to fix the problem.

**Steps to Reproduce:**
1. Navigate to the login page.
2. Enter invalid credentials and click **Login**.
3. Observe the red error banner.
4. Click inside the **Username** field and type a character.

**Expected:** Error banner dismisses (or fades out) as soon as editing begins.
**Actual:** Error banner remains visible until the Login button is clicked again.

**Attachments:**
```
[Screenshot: bug_003_error_persists.png — error visible while user types]
```

**Fix Suggestion:** Add an `oninput` event listener to both fields that hides
the error container when the user starts typing.

---

## 7. Exit Criteria

The login module will be considered **ready for release** when:

- [x] All High and Critical test cases pass (TC-001 to TC-015)
- [ ] BUG-002 (rate limiting) is fixed and verified ← **Blocking**
- [ ] BUG-003 (error persistence) is fixed and verified
- [x] No new Critical or High severity bugs remain open
- [x] Automated regression suite (`test_login.py`) passes with 0 failures
- [x] Test report generated and reviewed by QA Lead

---

*Document generated by QA_Web_Automation_Suite · June 2026*
