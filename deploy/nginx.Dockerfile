# 1단계: React(CRA) 빌드
FROM node:20-alpine AS build
WORKDIR /app

COPY web/package*.json ./
RUN npm ci

COPY web/ .
# API를 같은 서버의 /api로 호출하도록 빌드 (nginx가 Django로 전달)
ARG REACT_APP_API_URL=/api
ARG REACT_APP_GOOGLE_CLIENT_ID=
ARG REACT_APP_KAKAO_APP_KEY=
ENV REACT_APP_API_URL=$REACT_APP_API_URL \
    REACT_APP_GOOGLE_CLIENT_ID=$REACT_APP_GOOGLE_CLIENT_ID \
    REACT_APP_KAKAO_APP_KEY=$REACT_APP_KAKAO_APP_KEY \
    GENERATE_SOURCEMAP=false \
    NODE_OPTIONS=--max-old-space-size=1536
RUN npm run build

# 2단계: nginx로 서빙
FROM nginx:1.27-alpine
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/build /usr/share/nginx/html
