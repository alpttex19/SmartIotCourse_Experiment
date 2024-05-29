sudo docker build -t exp5:latest .
sudo docker tag exp5:latest 10.0.0.1:5000/exp5
sudo docker push 10.0.0.1:5000/exp5

