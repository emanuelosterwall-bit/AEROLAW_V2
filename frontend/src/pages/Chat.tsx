import { useParams, useNavigate } from "react-router-dom";
import {
  useConversation,
  useConversations,
  useCreateConversation,
  useSendMessage,
} from "../hooks/useChat";
import Header from "../components/layout/Header";
import ChatWindow from "../components/chat/ChatWindow";
import Button from "../components/ui/Button";
import Card, { CardBody } from "../components/ui/Card";
import { Plus, MessageSquare } from "lucide-react";
import EmptyState from "../components/ui/EmptyState";

export default function Chat() {
  const { conversationId } = useParams<{ conversationId: string }>();
  const navigate = useNavigate();
  const { data: convos } = useConversations();
  const { data: activeConvo } = useConversation(conversationId ?? "");
  const createConvo = useCreateConversation();
  const sendMessage = useSendMessage(conversationId ?? "");

  const handleNewConversation = async () => {
    const convo = await createConvo.mutateAsync("New Conversation");
    navigate(`/chat/${convo.id}`);
  };

  const handleSend = (content: string) => {
    sendMessage.mutate(content);
  };

  return (
    <div>
      <Header
        title="Q&A Chat"
        description="Ask compliance questions in plain language"
        action={
          <Button onClick={handleNewConversation}>
            <Plus className="h-4 w-4 mr-2" />
            New Chat
          </Button>
        }
      />

      <div className="flex gap-6">
        {/* Conversation sidebar */}
        <div className="w-64 flex-shrink-0 space-y-2">
          {convos?.conversations.map((c) => (
            <button
              key={c.id}
              onClick={() => navigate(`/chat/${c.id}`)}
              className={`w-full text-left p-3 rounded-lg text-sm transition-colors ${
                c.id === conversationId
                  ? "bg-navy-100 text-navy-800 font-medium"
                  : "text-navy-600 hover:bg-navy-50"
              }`}
            >
              <p className="truncate">{c.title || "Untitled"}</p>
              <p className="text-xs text-navy-400 mt-0.5">
                {new Date(c.updated_at).toLocaleDateString()}
              </p>
            </button>
          ))}
        </div>

        {/* Chat area */}
        <div className="flex-1">
          {conversationId && activeConvo ? (
            <ChatWindow
              messages={activeConvo.messages}
              onSend={handleSend}
              isLoading={sendMessage.isPending}
            />
          ) : (
            <Card>
              <CardBody>
                <EmptyState
                  icon={<MessageSquare className="h-12 w-12" />}
                  title="Select or start a conversation"
                  description="Choose an existing conversation from the sidebar or create a new one to start asking questions."
                  action={
                    <Button onClick={handleNewConversation}>
                      <Plus className="h-4 w-4 mr-2" />
                      New Chat
                    </Button>
                  }
                />
              </CardBody>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
