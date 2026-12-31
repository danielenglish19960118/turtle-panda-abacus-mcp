FROM node:22-alpine
LABEL io.modelcontextprotocol.server.name="io.github.danielenglish19960118/turtle-panda-abacus-mcp"
WORKDIR /app
COPY package.json server.json README.md LICENSE ./
COPY src ./src
USER node
ENTRYPOINT ["node", "src/index.js"]







