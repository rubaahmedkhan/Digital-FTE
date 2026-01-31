#!/usr/bin/env node

/**
 * WhatsApp MCP Server - Send WhatsApp messages via WhatsApp Web
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import pkg from 'whatsapp-web.js';
const { Client, LocalAuth } = pkg;
import qrcode from 'qrcode-terminal';
import path from 'path';
import { fileURLToPath } from 'url';
import dotenv from 'dotenv';

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// WhatsApp client setup
const SESSION_PATH = process.env.WHATSAPP_SESSION_PATH || path.join(__dirname, '../../whatsapp_session');

let whatsappClient = null;
let isClientReady = false;

/**
 * Initialize WhatsApp client
 */
async function initializeWhatsAppClient() {
  if (whatsappClient && isClientReady) {
    return whatsappClient;
  }

  return new Promise((resolve, reject) => {
    console.error('Initializing WhatsApp client...');

    whatsappClient = new Client({
      authStrategy: new LocalAuth({
        dataPath: SESSION_PATH
      }),
      puppeteer: {
        headless: false,
        args: ['--no-sandbox', '--disable-setuid-sandbox']
      }
    });

    // QR Code event
    whatsappClient.on('qr', (qr) => {
      console.error('QR Code received. Scan with WhatsApp:');
      qrcode.generate(qr, { small: true });
    });

    // Ready event
    whatsappClient.on('ready', () => {
      console.error('WhatsApp client is ready!');
      isClientReady = true;
      resolve(whatsappClient);
    });

    // Authentication events
    whatsappClient.on('authenticated', () => {
      console.error('WhatsApp authenticated successfully');
    });

    whatsappClient.on('auth_failure', (msg) => {
      console.error('WhatsApp authentication failed:', msg);
      isClientReady = false;
      reject(new Error('Authentication failed'));
    });

    // Disconnection event
    whatsappClient.on('disconnected', (reason) => {
      console.error('WhatsApp client disconnected:', reason);
      isClientReady = false;
    });

    // Initialize
    whatsappClient.initialize().catch(reject);
  });
}

/**
 * Format phone number for WhatsApp (add country code if needed)
 */
function formatPhoneNumber(phone) {
  // Remove all non-numeric characters
  let cleaned = phone.replace(/\D/g, '');

  // If doesn't start with country code, assume it needs one
  // This is a simple implementation - you may need to adjust based on your needs
  if (!cleaned.startsWith('1') && !cleaned.startsWith('91') && cleaned.length === 10) {
    // Assuming US/Canada, add +1. Change this based on your region.
    cleaned = '1' + cleaned;
  }

  // WhatsApp format: number@c.us
  return `${cleaned}@c.us`;
}

/**
 * Send WhatsApp message
 */
async function sendWhatsAppMessage(phoneNumber, message) {
  try {
    await initializeWhatsAppClient();

    if (!isClientReady) {
      return {
        success: false,
        error: 'WhatsApp client not ready. Please scan QR code.',
        message: 'Client not ready'
      };
    }

    const formattedNumber = formatPhoneNumber(phoneNumber);
    const result = await whatsappClient.sendMessage(formattedNumber, message);

    return {
      success: true,
      messageId: result.id._serialized,
      to: phoneNumber,
      message: `WhatsApp message sent successfully to ${phoneNumber}`
    };
  } catch (error) {
    return {
      success: false,
      error: error.message,
      message: `Failed to send WhatsApp message: ${error.message}`
    };
  }
}

/**
 * Get WhatsApp client status
 */
async function getWhatsAppStatus() {
  try {
    if (!whatsappClient) {
      return {
        status: 'not_initialized',
        ready: false,
        message: 'WhatsApp client not initialized'
      };
    }

    const state = await whatsappClient.getState();

    return {
      status: state,
      ready: isClientReady,
      message: isClientReady ? 'WhatsApp client is ready' : 'WhatsApp client not ready'
    };
  } catch (error) {
    return {
      status: 'error',
      ready: false,
      message: error.message
    };
  }
}

/**
 * Main server setup
 */
async function main() {
  const server = new Server(
    {
      name: 'whatsapp-mcp-server',
      version: '1.0.0',
    },
    {
      capabilities: {
        tools: {},
      },
    }
  );

  // List available tools
  server.setRequestHandler(ListToolsRequestSchema, async () => ({
    tools: [
      {
        name: 'send_whatsapp',
        description: 'Send a WhatsApp message to a phone number. Use this to send WhatsApp messages directly.',
        inputSchema: {
          type: 'object',
          properties: {
            phone_number: {
              type: 'string',
              description: 'Recipient phone number (include country code, e.g., +1234567890 or 1234567890)',
            },
            message: {
              type: 'string',
              description: 'Message content to send',
            },
          },
          required: ['phone_number', 'message'],
        },
      },
      {
        name: 'whatsapp_status',
        description: 'Check WhatsApp client connection status. Use this to verify if WhatsApp is connected and ready.',
        inputSchema: {
          type: 'object',
          properties: {},
        },
      },
    ],
  }));

  // Handle tool calls
  server.setRequestHandler(CallToolRequestSchema, async (request) => {
    const { name, arguments: args } = request.params;

    try {
      if (name === 'send_whatsapp') {
        const result = await sendWhatsAppMessage(args.phone_number, args.message);
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      } else if (name === 'whatsapp_status') {
        const result = await getWhatsAppStatus();
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      } else {
        throw new Error(`Unknown tool: ${name}`);
      }
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: JSON.stringify({
              success: false,
              error: error.message,
            }),
          },
        ],
        isError: true,
      };
    }
  });

  // Start server
  const transport = new StdioServerTransport();
  await server.connect(transport);

  console.error('WhatsApp MCP Server running on stdio');
}

main().catch((error) => {
  console.error('Server error:', error);
  process.exit(1);
});
