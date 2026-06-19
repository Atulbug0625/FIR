# Dockerfile for React Frontend

FROM node:18-alpine

WORKDIR /app

# Copy dependency files
COPY package.json ./

# Install npm dependencies
RUN npm install

# Copy source code
COPY . .

# Expose Vite dev port
EXPOSE 3000

# Start Vite dev server in host-exposed mode
CMD ["npm", "run", "dev"]
