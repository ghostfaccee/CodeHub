# CodeHub
A web application for marking completed tasks with gamification elements.

[![Django](https://img.shields.io/badge/Django-%23092E20.svg?logo=django&logoColor=white)](#)
[![SQLite](https://img.shields.io/badge/SQLite-%2307405e.svg?logo=sqlite&logoColor=white)](#)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=fff)](#)
[![HTML](https://img.shields.io/badge/HTML-%23E34F26.svg?logo=html5&logoColor=white)](#)
[![CSS](https://img.shields.io/badge/CSS-639?logo=css&logoColor=fff)](#)


## Interface
**path:** `/`
![/](assets/index.png)
**path:** `/profile/`
![/profile/](assets/profile.png)

## Quick start (Ubuntu)
```
git clone https://github.com/ghostfaccee/CodeHub.git
cd CodeHub
docker compose up --build -d
```
**The application will be available at** `127.0.0.1:8000`

### Stop container
```
docker compose down
```

### Logs
**To get logs in file format, use:**
```
docker compose logs > logs.txt
```

## License
MIT. You can find it in the root of the project.