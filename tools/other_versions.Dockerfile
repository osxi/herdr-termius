FROM python:3.9-slim
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends zsh
