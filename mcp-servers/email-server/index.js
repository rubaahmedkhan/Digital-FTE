#!/usr/bin/env node

/**
 * Email MCP Server - Sends emails via Gmail API
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import { google } from 'googleapis';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import dotenv from 'dotenv';

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Gmail API Setup
const SCOPES = ['https://www.googleapis.com/auth/gmail.send'];
const TOKEN_PATH = process.env.GMAIL_TOKEN_PATH || path.join(__dirname, '../../watchers/token.json');
const CREDENTIALS_PATH = process.env.GMAIL_CREDENTIALS_PATH || path.join(__dirname, '../../client_secret_483756140400-8ivo73bj3veeft4qije6n6ti4r1ft86b.apps.googleusercontent.com.json');

/**
 * Get authenticated Gmail client
 */
async function getGmailClient() {
  const credentials = JSON.parse(fs.readFileSync(CREDENTIALS_PATH, 'utf-8'));
  const token = JSON.parse(fs.readFileSync(TOKEN_PATH, 'utf-8'));

  const { client_id, client_secret, redirect_uris } = credentials.installed || credentials.web;
  const oAuth2Client = new google.auth.OAuth2(client_id, client_secret, redirect_uris[0]);

  oAuth2Client.setCredentials(token);

  return google.gmail({ version: 'v1', auth: oAuth2Client });
}

/**
 * Create email message in base64 format
 */
function createMessage(to, subject, body, from = 'me') {
  const message = [
    `To: ${to}`,
    `Subject: ${subject}`,
    '',
    body
  ].join('\n');

  const encodedMessage = Buffer.from(message)
    .toString('base64')
    .replace(/\+/g, '-')
    .replace(/\//g, '_')
    .replace(/=+$/, '');

  return { raw: encodedMessage };
}

/**
 * Send email via Gmail API
 */
async function sendEmail(to, subject, body) {
  try {
    const gmail = await getGmailClient();
    const message = createMessage(to, subject, body);

    const result = await gmail.users.messages.send({
      userId: 'me',
      requestBody: message,
    });

    return {
      success: true,
      messageId: result.data.id,
      message: `Email sent successfully to ${to}`,
    };
  } catch (error) {
    return {
      success: false,
      error: error.message,
      message: `Failed to send email: ${error.message}`,
    };
  }
}

/**
 * Draft email (doesn't send, just creates draft)
 */
async function draftEmail(to, subject, body) {
  try {
    const gmail = await getGmailClient();
    const message = createMessage(to, subject, body);

    const result = await gmail.users.drafts.create({
      userId: 'me',
      requestBody: {
        message: message,
      },
    });

    return {
      success: true,
      draftId: result.data.id,
      message: `Email draft created for ${to}`,
    };
  } catch (error) {
    return {
      success: false,
      error: error.message,
      message: `Failed to create draft: ${error.message}`,
    };
  }
}

/**
 * Main server setup
 */
async function main() {
  const server = new Server(
    {
      name: 'email-mcp-server',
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
        name: 'send_email',
        description: 'Send an email via Gmail. Use this to send actual emails.',
        inputSchema: {
          type: 'object',
          properties: {
            to: {
              type: 'string',
              description: 'Recipient email address',
            },
            subject: {
              type: 'string',
              description: 'Email subject line',
            },
            body: {
              type: 'string',
              description: 'Email body content (plain text)',
            },
          },
          required: ['to', 'subject', 'body'],
        },
      },
      {
        name: 'draft_email',
        description: 'Create an email draft without sending. Use this for emails that need review before sending.',
        inputSchema: {
          type: 'object',
          properties: {
            to: {
              type: 'string',
              description: 'Recipient email address',
            },
            subject: {
              type: 'string',
              description: 'Email subject line',
            },
            body: {
              type: 'string',
              description: 'Email body content (plain text)',
            },
          },
          required: ['to', 'subject', 'body'],
        },
      },
    ],
  }));

  // Handle tool calls
  server.setRequestHandler(CallToolRequestSchema, async (request) => {
    const { name, arguments: args } = request.params;

    try {
      if (name === 'send_email') {
        const result = await sendEmail(args.to, args.subject, args.body);
        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      } else if (name === 'draft_email') {
        const result = await draftEmail(args.to, args.subject, args.body);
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

  console.error('Email MCP Server running on stdio');
}

main().catch((error) => {
  console.error('Server error:', error);
  process.exit(1);
});
