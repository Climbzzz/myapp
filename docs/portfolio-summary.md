# Portfolio Summary

## Problem and Users

This project was developed to demonstrate a database-driven web application using Django and PostgreSQL. The application allows users to manage announcements through a web interface while supporting categories, search features, and business-rule validation.

## My Contribution

I designed and implemented CRUD functionality, category relationships, search and filtering features, service-layer business rules, transaction management, automated tests, and deployment documentation.

## Architecture and Data

The application uses Django as the web framework and PostgreSQL as the database backend. Django ORM handles communication between the application and database. Docker Compose is used to provide a consistent deployment environment.

## Reliability

Reliability is supported through automated testing, validation rules, transaction rollback protection, and database constraints. Transaction testing demonstrated that failed operations do not leave the database in an inconsistent state.

## Evidence

Project evidence includes:

- Working CRUD operations
- Advanced ORM queries
- Service-layer validation
- Transaction rollback testing
- Docker deployment
- 24 passing automated tests
- Deployment and operations documentation

## Reflection and Future Improvements

This project helped strengthen my understanding of database programming, Docker, Django services, transactions, and testing. Before public deployment I would improve security settings, enable HTTPS, introduce authentication features, and complete a production-ready deployment configuration.