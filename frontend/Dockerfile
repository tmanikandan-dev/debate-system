# Frontend Dockerfile — React (development server)
FROM node:20-alpine

WORKDIR /app

# Install dependencies first (better layer caching).
COPY package.json ./
RUN npm install

# Copy the rest of the frontend source.
COPY . .

EXPOSE 3000

# Start the React dev server.
CMD ["npm", "start"]
