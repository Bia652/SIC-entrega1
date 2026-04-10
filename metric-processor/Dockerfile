# Use the official Python image as a base
FROM python:3.12

# Set the working directory in the container
WORKDIR /app

# Copy the source code and install dependencies
COPY metric-processor.py .
RUN pip install paho-mqtt mysql-connector-python

# Command to run the application with unbuffered output
CMD ["python", "-u", "metric-processor.py"]