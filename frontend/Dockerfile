FROM node:20-alpine AS deps
WORKDIR /app
RUN apk add --no-cache libc6-compat
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci --ignore-scripts

FROM node:20-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY frontend/ .
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm run build

FROM nginx:1.25-alpine
RUN rm -rf /etc/nginx/conf.d/default.conf
RUN <<EOF
cat > /etc/nginx/conf.d/default.conf <<'NGINX_CONF'
server {
    listen 3000;
    root /app/out;
    index index.html;
    location / { try_files $uri $uri/ /index.html; }
    location ~* \.(js|css|woff2?|svg|webp|avif|png|jpg|jpeg|gif|ico)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
NGINX_CONF
EOF

COPY --from=builder /app/out /app/out
EXPOSE 3000
CMD ["nginx", "-g", "daemon off;"]
