FROM node:20-alpine AS builder

WORKDIR /app

COPY package*.json ./

RUN npm ci

COPY . .

RUN npm run build


FROM node:20-alpine AS runner

# npm 10.8.2, incluido en esta imagen, trae cross-spawn 7.0.3 (CVE-2026-137199).
RUN npm pack cross-spawn@7.1.2 \
 && tar -xzf cross-spawn-7.1.2.tgz \
 && rm -rf /usr/local/lib/node_modules/npm/node_modules/cross-spawn cross-spawn-7.1.2.tgz \
 && mv package /usr/local/lib/node_modules/npm/node_modules/cross-spawn

WORKDIR /app

ENV NODE_ENV=production

COPY --from=builder /app/package*.json ./
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public

EXPOSE 3000

CMD ["npm", "start"]
