# SocialMediaLite
Developed a Python-based social networking application integrating SQLite for persistent data storage. Implemented user authentication, profile management, content publishing, and relational queries to retrieve social connections. Designed a CSV-to-database ingestion pipeline using Pandas and utilized parameterized SQL queries. 


The finished application will allow users to:
- Register and securely sign in.
- Create and customize their profiles.
- Publish, edit, and delete posts.
- Follow and unfollow other users.
- View a personalized social feed.
- Like and comment on posts.
- Search for users.


Layer	                  Technology
Frontend	              React, TypeScript, CSS
Backend	                Python, FastAPI
Database	              SQLite initially, PostgreSQL later
ORM	                    SQLAlchemy
Authentication	        Password hashing and token-based authentication
Database migrations	    Alembic
Testing	                Pytest, Vitest
CI/CD	                  GitHub Actions
Deployment	            Docker
