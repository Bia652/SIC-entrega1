# Use the official Python image as a base
FROM python:3.12

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file and install dependencies
COPY metric_simulator.py .

# Command to run the application with unbuffered output
CMD ["python", "-u", "metric-simulator.py"]  
