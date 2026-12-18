FROM node:24-alpine AS builder
WORKDIR /client
COPY package*.json ./
RUN npm ci --no-audit
COPY . .
RUN npm run build
FROM nginxinc/nginx-unprivileged:1.28-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /client/dist /usr/share/nginx/html
USER 101
