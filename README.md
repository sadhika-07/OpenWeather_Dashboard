# 🌦️ OpenWeather Dashboard – Weather Forecast Application

A responsive and interactive **Weather Dashboard Web Application** developed using Python Flask and OpenWeather API.

This project allows users to search for cities and retrieve real-time weather information through an attractive and user-friendly dashboard.

---

## 📌 Project Overview

OpenWeather Dashboard is a web-based application designed to provide real-time weather information for different cities.

The application uses the OpenWeather API to retrieve weather data and Flask to handle backend operations and API requests.

It demonstrates practical implementation of API integration, Python web development, database connectivity, and frontend design.

---

## ✨ Features

- 🌍 **City Search:** Search weather information using city names.
- 🌡️ **Live Weather Updates:** Retrieve current weather information through OpenWeather API.
- ☁️ **Weather Conditions:** Display temperature and available weather details.
- 📍 **Location-Based Search:** Retrieve weather information for different locations.
- 🔄 **API Integration:** Fetch and process external weather API responses.
- 🗄️ **Database Integration:** Connect application functionality with MySQL.
- 📱 **Responsive Interface:** Designed using Bootstrap 5.
- 🌙 **Modern UI:** Attractive weather dashboard interface.
- ⚠️ **Error Handling:** Handle invalid city names and API request errors.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| OpenWeather API | Real-time weather data |
| MySQL | Database management |
| HTML5 | Webpage structure |
| CSS3 | Custom styling |
| Bootstrap 5 | Responsive design |
| JavaScript | Frontend interactions |
| Postman | API testing |

---

## 🏗️ Project Architecture

The application follows a Flask-based web architecture.

```text
OpenWeather_Dashboard/
│
├── app.py
├── config.py
├── requirements.txt
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── img/
│
├── .env
├── .gitignore
└── README.md
```

*Note: Adjust this structure to match your actual project files.*

---

## ⚙️ How the Application Works

1. The user opens the OpenWeather Dashboard.
2. The user enters a city name.
3. Flask receives the city search request.
4. The backend sends a request to the OpenWeather API.
5. The API returns weather information in JSON format.
6. Flask processes the response.
7. The application displays the retrieved weather information on the dashboard.

---

## 💻 Installation and Setup

Follow these steps to run the application locally.

### 1. Clone the Repository

```bash
git clone
