FROM ubuntu

RUN apt install python3 -y

#install flask
RUN pip install flask

#working directory
WORKDIR /code

copy . . 

#run app
CMD ["python3", "-m","run","--host","0.0.0.0"]
