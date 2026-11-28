from app import create_app

dev_app = create_app("development")
prod_app = create_app("production")

print("DEV DEBUG:", dev_app.config["DEBUG"])
print("DEV DB_PATH:", dev_app.config["DB_PATH"])
print("PROD DEBUG:", prod_app.config["DEBUG"])
print("PROD DB_PATH:", prod_app.config["DB_PATH"])
