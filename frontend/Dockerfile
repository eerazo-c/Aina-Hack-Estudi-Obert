ARG NODE_VERSION=20-slim
FROM node:${NODE_VERSION}

WORKDIR /app

# Redirige la caché de npm a /tmp para evitar errores EACCES al instalar paquetes
ENV NPM_CONFIG_CACHE=/tmp/.npm

COPY package*.json ./
RUN npm install

COPY . .

# Asigna la propiedad de /app y node_modules al usuario estándar (1000:1000)
RUN chown -R 1000:1000 /app

USER 1000

EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
