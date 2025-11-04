# Stage 1: Build the React application
FROM node:20-alpine as builder

WORKDIR /app

COPY package.json .
COPY package-lock.json .

RUN npm install

COPY . .

RUN npm run build

# Stage 2: Serve the static files with a lightweight web server
FROM alpine:latest

WORKDIR /app

# Install a simple static file server
RUN apk add --no-cache nodejs npm
RUN npm install -g serve

COPY --from=builder /app/dist ./dist

EXPOSE 5173

CMD ["serve", "-s", "dist", "-l", "5173"]
