document.addEventListener('DOMContentLoaded', () => {
    // DOM Element selections
    const loginToggle = document.getElementById('login-toggle');
    const sidebar = document.getElementById('sidebar');
    const sidebarTitle = document.getElementById('sidebar-title');
    const closeBtn = document.querySelector('.close-btn');
    const sidebarContent = document.getElementById('sidebar-content');
    const heroSection = document.getElementById('hero-section');
    const dynamicContentSection = document.getElementById('dynamic-content');
    const contentContainer = document.getElementById('data-cards-container');
    const dynamicContentTitle = document.getElementById('dynamic-content-title');

    // HTML templates for dynamic injection
    const loginTemplate = `
        <form id="login-form" class="login-form">
            <p class="demo-creds">Demo Credentials: <br> Username: student1 <br>Password: password123</p>
            <input type="text" id="username" placeholder="Username" required>
            <input type="password" id="password" placeholder="Password" required>
            <button type="submit" class="login-dashboard-btn">Login to Dashboard</button>
            <p id="login-message" class="login-message"></p>
        </form>
    `;
    const dashboardTemplate = `
        <div class="quick-access-links">
            <a href="#" class="quick-link" data-endpoint="timetable">
                <i class="fa-solid fa-calendar-alt"></i> Timetable
            </a>
            <a href="#" class="quick-link" data-endpoint="fees">
                <i class="fa-solid fa-dollar-sign"></i> Fee Deadlines
            </a>
            <a href="#" class="quick-link" data-endpoint="assignments">
                <i class="fa-solid fa-clipboard-check"></i> Assignments
            </a>
            <a href="#" class="quick-link" data-endpoint="academics">
                <i class="fa-solid fa-graduation-cap"></i> Academics
            </a>
        </div>
        <div class="accordion">
            <div class="accordion-item">
                <div class="accordion-header">
                    <i class="fa-solid fa-bell"></i> Event Updates & Notices
                    <i class="fa-solid fa-chevron-down"></i>
                </div>
                <div class="accordion-content">
                    <a href="#">TechFest 2025</a>
                    <a href="#">Mid-Semester Exams</a>
                </div>
            </div>
            <div class="accordion-item">
                <div class="accordion-header">
                    <i class="fa-solid fa-book"></i> Study Resources
                    <i class="fa-solid fa-chevron-down"></i>
                </div>
                <div class="accordion-content">
                    <a href="#">Lecture Notes</a>
                    <a href="#">Previous Year Questions</a>
                    <a href="#">Syllabus</a>
                </div>
            </div>
        </div>
        <button class="logout-btn">Logout</button>
    `;

    const renderSidebar = () => {
        const token = localStorage.getItem('userToken');
        if (token) {
            loginToggle.textContent = 'Dashboard';
            sidebarTitle.textContent = 'Student Dashboard';
            sidebarContent.innerHTML = dashboardTemplate;
        } else {
            loginToggle.textContent = 'Login';
            sidebarTitle.textContent = 'Student Login';
            sidebarContent.innerHTML = loginTemplate;
        }
        attachDynamicListeners();
    };

    const attachDynamicListeners = () => {
        const loginForm = document.getElementById('login-form');
        if (loginForm) {
            loginForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const username = loginForm.querySelector('#username').value;
                const password = loginForm.querySelector('#password').value;
                const loginMessage = loginForm.querySelector('#login-message');
                try {
                    const response = await fetch('/login', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ username, password })
                    });
                    const result = await response.json();
                    if (response.ok) {
                        localStorage.setItem('userToken', result.access_token);
                        loginMessage.textContent = 'Login successful!';
                        loginMessage.style.color = 'green';
                        renderSidebar();
                        sidebar.classList.remove('open');
                    } else {
                        loginMessage.textContent = result.detail || 'An error occurred.';
                        loginMessage.style.color = 'red';
                    }
                } catch (error) {
                    loginMessage.textContent = 'Error: Could not connect to the server.';
                    loginMessage.style.color = 'red';
                }
            });
        }
        const logoutBtn = document.querySelector('.logout-btn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', (e) => {
                e.preventDefault();
                localStorage.removeItem('userToken');
                renderSidebar();
                document.location.reload();
            });
        }
        const quickLinks = document.querySelectorAll('.quick-link');
        quickLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const endpoint = link.dataset.endpoint;
                const title = link.textContent.trim();
                fetchAndRenderData(endpoint, title);
                sidebar.classList.remove('open');
            });
        });
        const accordionHeaders = document.querySelectorAll('.accordion-header');
        accordionHeaders.forEach(header => {
            header.addEventListener('click', () => {
                const accordionContent = header.nextElementSibling;
                if (accordionContent) {
                    accordionContent.style.display = accordionContent.style.display === 'flex' ? 'none' : 'flex';
                    const icon = header.querySelector('i:last-child');
                    icon.classList.toggle('fa-chevron-down');
                    icon.classList.toggle('fa-chevron-up');
                }
            });
        });
    };

    const renderTimetable = (data) => {
        return data.map(item => `
            <div class="data-card timetable">
                <div class="card-details">
                    <h4>${item.subject}</h4>
                    <p>${item.day} • ${item.time}</p>
                    <p>Room: ${item.room}</p>
                </div>
                <i class="fa-solid fa-calendar-alt card-icon"></i>
            </div>
        `).join('');
    };

    const renderFees = (data) => {
        return data.map(item => `
            <div class="data-card fees">
                <div class="card-details">
                    <h4>${item.item}</h4>
                    <p>₹${item.amount}</p>
                    <p>Due: ${item.due_date}</p>
                </div>
                <i class="fa-solid fa-dollar-sign card-icon"></i>
            </div>
        `).join('');
    };

    const renderAssignments = (data) => {
        return data.map(item => `
            <div class="data-card assignments">
                <div class="card-details">
                    <h4>${item.title}</h4>
                    <p>Course: ${item.course}</p>
                    <p>Due: ${item.due_date}</p>
                </div>
                <i class="fa-solid fa-clipboard-check card-icon"></i>
            </div>
        `).join('');
    };

    const fetchAndRenderData = async (endpoint, title) => {
        const token = localStorage.getItem('userToken');
        if (!token) {
            contentContainer.innerHTML = `<p style="text-align:center;">Please log in to view ${title}.</p>`;
            return;
        }
        heroSection.style.display = 'none';
        dynamicContentSection.style.display = 'block';
        dynamicContentTitle.textContent = title;
        contentContainer.innerHTML = `<p style="text-align:center;">Loading ${title}...</p>`;
        try {
            const response = await fetch(`/${endpoint}`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });
            if (response.ok) {
                const result = await response.json();
                let renderedCards = '';
                if (endpoint === 'timetable') {
                    renderedCards = renderTimetable(result.data);
                } else if (endpoint === 'fees') {
                    renderedCards = renderFees(result.data);
                } else if (endpoint === 'assignments') {
                    renderedCards = renderAssignments(result.data);
                } else {
                    renderedCards = `<h3>${title}</h3><pre>${JSON.stringify(result.data, null, 2)}</pre>`;
                }
                contentContainer.innerHTML = `
                    <div class="data-cards-container">
                        ${renderedCards}
                    </div>
                `;
            } else if (response.status === 401) {
                contentContainer.innerHTML = `<p style="text-align:center;">Unauthorized. Please log in again.</p>`;
                localStorage.removeItem('userToken');
                renderSidebar();
                heroSection.style.display = 'block';
                dynamicContentSection.style.display = 'none';
            } else {
                contentContainer.innerHTML = `<p style="text-align:center;">Error: ${response.status} - ${response.statusText}</p>`;
                heroSection.style.display = 'block';
                dynamicContentSection.style.display = 'none';
            }
        } catch (error) {
            contentContainer.innerHTML = `<p style="text-align:center;">Error fetching data.</p>`;
            heroSection.style.display = 'block';
            dynamicContentSection.style.display = 'none';
        }
    };

    const chatbotButton = document.getElementById('chatbot-button');
    const chatbotWindow = document.getElementById('chatbot-window');
    chatbotButton.addEventListener('click', () => {
        chatbotWindow.style.display = chatbotWindow.style.display === 'flex' ? 'none' : 'flex';
    });

    const homeLink = document.querySelector('.nav-links a[href="#"]');
    homeLink.addEventListener('click', (e) => {
        e.preventDefault();
        heroSection.style.display = 'block';
        dynamicContentSection.style.display = 'none';
        sidebar.classList.remove('open');
    });

    const backToHomeBtn = document.getElementById('back-to-home-btn');
    backToHomeBtn.addEventListener('click', () => {
        heroSection.style.display = 'block';
        dynamicContentSection.style.display = 'none';
        sidebar.classList.remove('open');
    });

    renderSidebar();
});