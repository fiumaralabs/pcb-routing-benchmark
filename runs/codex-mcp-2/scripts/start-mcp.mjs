import {logger} from '../mcp-server/dist/logger.js';
logger.setLogDir(process.cwd()+'/logs');
await import('../mcp-server/dist/index.js');
