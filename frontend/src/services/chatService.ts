import { api } from "../config/api";
import type {
  Conversation,
  ConversationListResponse,
  Message,
} from "../types/chat";

export const chatService = {
  async listConversations(): Promise<ConversationListResponse> {
    const { data } = await api.get("/chat/conversations");
    return data;
  },

  async getConversation(id: string): Promise<Conversation> {
    const { data } = await api.get(`/chat/conversations/${id}`);
    return data;
  },

  async createConversation(title?: string): Promise<Conversation> {
    const { data } = await api.post("/chat/conversations", { title });
    return data;
  },

  async sendMessage(conversationId: string, content: string): Promise<Message> {
    const { data } = await api.post(
      `/chat/conversations/${conversationId}/messages`,
      { content }
    );
    return data;
  },
};
