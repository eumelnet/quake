FROM python:3.12-alpine AS build
WORKDIR /app
COPY build.py launcher.html game.js ./
RUN python build.py && mkdir -p dist/id1

FROM nginxinc/nginx-unprivileged:stable-alpine
COPY --from=build /app/dist/ /usr/share/nginx/html/
EXPOSE 8080
