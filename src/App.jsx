import React, { useEffect, useRef, useState } from 'react'
import useVedicAI from './hooks/useVedicAI'

// ChatGPT-like React + TailwindCSS chat interface for "Vedic AI"
export default function App() {
  // State management
  const [conversations, setConversations] = useState([])
  const [activeId, setActiveId] = useState(null)
  const [ayurvedaType, setAyurvedaType] = useState('general-wellness')
  const [language, setLanguage] = useState('english')
  const [input, setInput] = useState('')
  const [isSending, setIsSending] = useState(false)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')
  const [dropdownOpen, setDropdownOpen] = useState(false)
  const [modelDropdownOpen, setModelDropdownOpen] = useState(false)
  const [model, setModel] = useState('vedic-ai-base')
  const [userPlan, setUserPlan] = useState('Free')
  const [activeMenu, setActiveMenu] = useState('new-chat')
  const [showSearchModal, setShowSearchModal] = useState(false)
  const [showLibraryModal, setShowLibraryModal] = useState(false)
  const [showSettingsModal, setShowSettingsModal] = useState(false)
  const [showProfileMenu, setShowProfileMenu] = useState(false)
  const [activeSettingsTab, setActiveSettingsTab] = useState('general')
  const [hasStartedChat, setHasStartedChat] = useState(false)
  
  // Vedic AI hook
  const { 
    sendMessage: sendToVedicAI, 
    isLoading: isVedicAILoading, 
    error: vedicAIError, 
    isBackendAvailable,
    clearError 
  } = useVedicAI()
  
  // Refs
  const fileInputRef = useRef()
  const messagesEndRef = useRef()
  const textareaRef = useRef()
  const dropdownRef = useRef()
  const modelDropdownRef = useRef()
  const profileMenuRef = useRef()

  // Load from localStorage on mount
  useEffect(() => {
    let savedData = null
    try {
      const saved = localStorage.getItem('vedic-ai-chat')
      if (saved) {
        savedData = JSON.parse(saved)
        setConversations(savedData.conversations || [])
        setActiveId(savedData.activeId || null)
        setAyurvedaType(savedData.ayurvedaType || 'general-wellness')
        setLanguage(savedData.language || 'english')
        setModel(savedData.model || 'vedic-ai-base')
        setUserPlan(savedData.userPlan || 'Free')
        setHasStartedChat(savedData.hasStartedChat || false)
      } else {
        // Create first conversation
        const firstConv = createNewConversation()
        setConversations([firstConv])
        setActiveId(firstConv.id)
      }
    } catch (error) {
      console.error('Error loading from localStorage:', error)
      const firstConv = createNewConversation()
      setConversations([firstConv])
      setActiveId(firstConv.id)
    }
    
    // Keep in light mode (saffron and white theme)
    document.documentElement.classList.remove('dark')
  }, [])

  // Save to localStorage when state changes
  useEffect(() => {
    localStorage.setItem('vedic-ai-chat', JSON.stringify({
      conversations,
      activeId,
      ayurvedaType,
      language,
      model,
      userPlan,
      hasStartedChat
    }))
  }, [conversations, activeId, ayurvedaType, language, model, userPlan, hasStartedChat])


  // Helper functions
  function createNewConversation() {
    return {
      id: Date.now().toString(),
      title: 'New conversation',
      ayurvedaType: ayurvedaType,
      language: language,
      messages: [],
      createdAt: new Date().toISOString()
    }
  }

  function addNewConversation() {
    const newConv = createNewConversation()
    setConversations(prev => [newConv, ...prev])
    setActiveId(newConv.id)
  }

  function updateConversationTitle(convId, title) {
    setConversations(prev => 
      prev.map(conv => 
        conv.id === convId ? { ...conv, title } : conv
      )
    )
  }

  function updateActiveMessages(updater) {
    setConversations(prev => 
      prev.map(conv => 
        conv.id === activeId 
          ? { ...conv, messages: updater(conv.messages || []) }
          : conv
      )
    )
  }

  function deleteConversation(convId) {
    setConversations(prev => prev.filter(conv => conv.id !== convId))
    if (activeId === convId) {
      const remaining = conversations.filter(conv => conv.id !== convId)
      setActiveId(remaining.length > 0 ? remaining[0].id : null)
    }
  }

  // Chat functionality
  async function handleSend() {
    if (!input.trim() || isSending) return

    const userMessage = {
      role: 'user',
      content: input.trim(),
      timestamp: new Date().toISOString()
    }

    // Mark that user has started chatting
    setHasStartedChat(true)

    // Add user message
    updateActiveMessages(msgs => [...msgs, userMessage])
    
    // Update conversation title if it's the first message
    const activeConv = conversations.find(c => c.id === activeId)
    if (activeConv && activeConv.messages.length === 0) {
      const title = input.trim().slice(0, 50) + (input.trim().length > 50 ? '...' : '')
      updateConversationTitle(activeId, title)
    }

    const userInput = input.trim()
    setInput('')
    setIsSending(true)

    // Create assistant message placeholder
    const assistantMessage = {
      role: 'assistant',
      content: '',
      timestamp: new Date().toISOString(),
      sources: [],
      intent: null,
      confidence: 0
    }
    updateActiveMessages(msgs => [...msgs, assistantMessage])

    // Call Vedic AI backend
    try {
      const response = await sendToVedicAI(userInput, activeId, 'user')
      
      if (response.success && !response.fallback) {
        // Update assistant message with real response
        updateActiveMessages(msgs => {
          const newMsgs = [...msgs]
          const lastMsg = newMsgs[newMsgs.length - 1]
          if (lastMsg.role === 'assistant') {
            lastMsg.content = response.data.message
            lastMsg.sources = response.data.sources || []
            lastMsg.intent = response.data.intent
            lastMsg.confidence = response.data.confidence
            lastMsg.style = response.data.style
          }
          return newMsgs
        })
      } else {
        // Fallback to simulated response if backend is unavailable
        await simulateStreamingResponse(userInput)
      }
    } catch (error) {
      console.error('Error sending message:', error)
      // Update the assistant message with error
      updateActiveMessages(msgs => {
        const newMsgs = [...msgs]
        const lastMsg = newMsgs[newMsgs.length - 1]
        if (lastMsg.role === 'assistant') {
          lastMsg.content = 'Sorry, I encountered an error. Please try again.'
        }
        return newMsgs
      })
    } finally {
      setIsSending(false)
    }
  }

  async function simulateStreamingResponse(userInput) {
    // Get Ayurveda type display name
    const ayurvedaDisplayName = ayurvedaType.replace('-', ' ').replace(/\b\w/g, l => l.toUpperCase())
    
    // Dummy API response - replace with real API call
    const responses = [
      `Namaste! I understand you're asking about: "${userInput}" in the context of ${ayurvedaDisplayName}.\n\nAs your Vedic AI assistant, I'm here to provide guidance based on ancient Ayurvedic wisdom. This is a simulated response that would normally connect to your LLM backend via \`/api/chat\` with the selected focus area and language preferences.\n\nCurrent settings:\n• Ayurveda Focus: ${ayurvedaDisplayName}\n• Language: ${language.charAt(0).toUpperCase() + language.slice(1)}\n\nThe response streams in real-time, character by character, creating a smooth typing effect.`,
      `Thank you for your question: "${userInput}".\n\nIn the realm of ${ayurvedaDisplayName}, Vedic AI combines ancient wisdom with modern understanding. Here's what I can offer:\n\n• Personalized Ayurvedic guidance\n• Dosha-specific recommendations\n• Herbal remedy suggestions\n• Lifestyle and dietary advice\n• Yoga and meditation practices\n\nYour current focus area (${ayurvedaDisplayName}) helps me provide more targeted responses. Would you like to explore any specific aspect of Ayurveda?`,
      `Fascinating question about "${userInput}"!\n\nFrom an Ayurvedic perspective focusing on ${ayurvedaDisplayName}, here are some insights:\n\n1. This response is tailored to your selected focus area\n2. The interface supports multiple conversations with different Ayurvedic themes\n3. Your language preference (${language}) is noted for future responses\n4. All conversations are saved locally for your reference\n5. You can switch between different Ayurvedic focus areas anytime\n\nFeel free to ask about any aspect of Ayurveda, yoga, or holistic wellness!`
    ]
    
    const response = responses[Math.floor(Math.random() * responses.length)]
    
    // Simulate streaming by gradually revealing characters
    let currentContent = ''
    for (let i = 0; i <= response.length; i++) {
      currentContent = response.slice(0, i)
      updateActiveMessages(msgs => {
        const newMsgs = [...msgs]
        const lastMsg = newMsgs[newMsgs.length - 1]
        if (lastMsg.role === 'assistant') {
          lastMsg.content = currentContent
        }
        return newMsgs
      })
      
      // Variable delay to simulate realistic typing
      await new Promise(resolve => setTimeout(resolve, Math.random() * 30 + 10))
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  function handleFileUpload(e) {
    const files = e.target.files
    if (!files || files.length === 0) return

    const file = files[0]
    const fileMessage = {
      role: 'user',
      content: `📎 Uploaded file: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`,
      files: [{ name: file.name, size: file.size, type: file.type }],
      timestamp: new Date().toISOString()
    }
    
    updateActiveMessages(msgs => [...msgs, fileMessage])
    e.target.value = '' // Reset file input
  }

  function autoResizeTextarea() {
    const textarea = textareaRef.current
    if (!textarea) return
    
    textarea.style.height = 'auto'
    const newHeight = Math.min(textarea.scrollHeight, 200)
    textarea.style.height = newHeight + 'px'
  }

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [conversations.find(c => c.id === activeId)?.messages?.length])

  // Close dropdowns and modals when clicking outside
  useEffect(() => {
    function handleClickOutside(event) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setDropdownOpen(false)
      }
      if (modelDropdownRef.current && !modelDropdownRef.current.contains(event.target)) {
        setModelDropdownOpen(false)
      }
      if (profileMenuRef.current && !profileMenuRef.current.contains(event.target)) {
        setShowProfileMenu(false)
      }
    }

    function handleEscapeKey(event) {
      if (event.key === 'Escape') {
        setShowSearchModal(false)
        setShowLibraryModal(false)
        setShowSettingsModal(false)
        setShowProfileMenu(false)
        setDropdownOpen(false)
        setModelDropdownOpen(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    document.addEventListener('keydown', handleEscapeKey)
    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
      document.removeEventListener('keydown', handleEscapeKey)
    }
  }, [])

  // Filter conversations based on search
  const filteredConversations = conversations.filter(conv =>
    conv.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
    conv.messages.some(msg => msg.content.toLowerCase().includes(searchQuery.toLowerCase()))
  )

  const activeConversation = conversations.find(c => c.id === activeId)

  // Get display name for Ayurveda type
  function getAyurvedaDisplayName(type) {
    const options = {
      'general-wellness': '🌿 General Wellness',
      'dosha-balance': '⚖️ Dosha Balance',
      'diet-nutrition': '🥗 Diet & Nutrition',
      'herbal-remedies': '🌱 Herbal Remedies',
      'yoga-meditation': '🧘 Yoga & Meditation',
      'panchakarma': '🔄 Panchakarma',
      'seasonal-care': '🌸 Seasonal Care',
      'mental-health': '🧠 Mental Health',
      'women-health': '👩 Women\'s Health',
      'children-health': '👶 Children\'s Health'
    }
    return options[type] || '🌿 General Wellness'
  }

  // Get display name for model
  function getModelDisplayName(modelType) {
    const options = {
      'vedic-ai-small': '🧘 VedicAI-Small',
      'vedic-ai-base': '🌿 VedicAI-Base',
      'vedic-ai-advanced': '⚡ VedicAI-Advanced',
      'vedic-ai-pro': '👑 VedicAI-Pro'
    }
    return options[modelType] || '🌿 VedicAI-Base'
  }

  return (
    <div className="h-screen flex overflow-hidden bg-white text-gray-800">
      {/* Sidebar */}
      <div className={`${sidebarOpen ? 'w-80' : 'w-0'} transition-all duration-300 overflow-hidden bg-white border-r border-amber-200 flex flex-col`}>
        {/* Header Section */}
        <div className="p-4 border-b border-amber-200">
          <div className="flex items-center justify-center">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-orange-400 to-orange-600 flex items-center justify-center">
                <span className="text-white text-sm font-bold">V</span>
              </div>
              <span className="text-lg font-semibold text-gray-800">Vedic AI</span>
            </div>
          </div>
        </div>

        {/* Top Section - New Chat Button */}
        <div className="p-4">
          <button
            onClick={() => {
              addNewConversation()
              setActiveMenu('new-chat')
            }}
            className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 bg-white text-amber-600 hover:bg-amber-50 shadow-md shadow-amber-200/30 border border-amber-200"
          >
            <svg className="w-4 h-4 text-orange-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            <span>New chat</span>
          </button>
        </div>

        {/* Middle Section - Menu Items and Conversations */}
        <div className="flex-1 overflow-hidden flex flex-col">
          {/* Menu Items */}
          <div className="px-4 pb-3 space-y-1">
            {/* Library */}
            <button 
              onClick={() => {
                setActiveMenu('library')
                setShowLibraryModal(true)
              }}
              className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 bg-white text-amber-600 hover:bg-amber-50 shadow-md shadow-amber-200/30 border border-amber-200"
            >
              <svg className="w-4 h-4 text-orange-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
              </svg>
              <span>Library</span>
            </button>

          </div>

          {/* Divider */}
          <div className="px-4 pb-3">
            <div className="border-t border-orange-200"></div>
          </div>

          {/* Search Bar */}
          <div className="px-4 pb-3">
            <div className="relative">
              <svg className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-orange-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              <input
                type="text"
                placeholder="Search conversations..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full rounded-xl pl-10 pr-4 py-3 text-sm focus:outline-none focus:ring-2 focus:border-transparent transition-all bg-white border-2 border-amber-200 text-gray-800 placeholder-amber-400 focus:ring-amber-400 shadow-md shadow-amber-200/20"
              />
            </div>
          </div>
          
          {/* Conversations List */}
          <div className="flex-1 overflow-y-auto px-2">
            <div className="space-y-1">
              {filteredConversations.map((conv) => (
                <div
                  key={conv.id}
                  onClick={() => setActiveId(conv.id)}
                  className={`group relative flex items-center gap-3 p-3 rounded-xl cursor-pointer transition-all duration-200 ${
                    conv.id === activeId 
                      ? 'bg-amber-50 border-2 border-amber-300 shadow-md shadow-amber-200/30'
                      : 'hover:bg-amber-50 border border-transparent shadow-sm shadow-amber-200/20'
                  }`}
                >
                  {/* Chat Icon */}
                  <div className="flex-shrink-0">
                    <svg className="w-4 h-4 text-orange-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                    </svg>
                  </div>
                  
                  {/* Conversation Title */}
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-medium truncate text-gray-800">{conv.title}</h3>
                    <p className="text-xs mt-0.5 text-orange-600">
                      {conv.messages.length} messages
                    </p>
                  </div>
                  
                  {/* Delete Button */}
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      deleteConversation(conv.id)
                    }}
                     className="opacity-0 group-hover:opacity-100 p-1.5 rounded-lg transition-all duration-200 hover:bg-orange-200"
                    title="Delete conversation"
                  >
                    <svg className="w-4 h-4 text-gray-400 hover:text-red-400 transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                  </button>
                </div>
              ))}
              
              {filteredConversations.length === 0 && searchQuery && (
                 <div className="text-center py-8">
                   <p className="text-sm text-orange-600">No conversations found</p>
                 </div>
              )}
        </div>
          </div>
        </div>

        {/* Bottom Section - Model Selector, Settings, Profile */}
          <div className="border-t p-4 space-y-3 border-amber-200">


          {/* Profile Bar */}
          <div className="relative" ref={profileMenuRef}>
            <div 
              onClick={() => setShowProfileMenu(!showProfileMenu)}
              className="bg-white border border-amber-200 rounded-lg p-3 shadow-md shadow-amber-200/20 cursor-pointer hover:bg-amber-50 transition-colors"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-gradient-to-br from-amber-400 to-orange-500 flex items-center justify-center">
                    <span className="text-white font-semibold text-sm">U</span>
                  </div>
                  <div className="flex flex-col">
                    <span className="text-gray-800 font-medium text-sm">USER</span>
                    <span className="text-amber-600 text-xs">{userPlan} Plan</span>
                  </div>
                </div>
                <svg className={`w-4 h-4 text-amber-600 transition-transform ${showProfileMenu ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>
            
            {/* Profile Menu Dropdown */}
            {showProfileMenu && (
              <div className="absolute bottom-full left-0 right-0 mb-2 bg-white border border-amber-200 rounded-lg shadow-xl shadow-amber-200/30 z-50">
                <div className="py-2">
                  {/* Upgrade Plan */}
                  <button className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-amber-50 flex items-center gap-3">
                    <svg className="w-4 h-4 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
                    </svg>
                    Upgrade plan
                  </button>
                  
                  {/* Customize */}
                  <button className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-amber-50 flex items-center gap-3">
                    <svg className="w-4 h-4 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 100 4m0-4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 100 4m0-4v2m0-6V4" />
                    </svg>
                    Customize Vedic AI
                  </button>
                  
                  {/* Settings */}
                  <button 
                    onClick={() => {
                      setShowSettingsModal(true)
                      setShowProfileMenu(false)
                    }}
                    className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-amber-50 flex items-center gap-3"
                  >
                    <svg className="w-4 h-4 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    </svg>
                    Settings
                  </button>
                  
                  {/* Divider */}
                  <div className="border-t border-amber-200 my-1"></div>
                  
                  {/* Help */}
                  <button className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-amber-50 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <svg className="w-4 h-4 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                      Help
                    </div>
                    <svg className="w-3 h-3 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                    </svg>
                  </button>
                  
                  {/* Log out */}
                  <button className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-amber-50 flex items-center gap-3">
                    <svg className="w-4 h-4 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                    </svg>
                    Log out
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {/* Top Navigation */}
         <header className="border-b px-6 py-4 bg-white border-amber-200">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              {!sidebarOpen && (
                <button
                  onClick={() => setSidebarOpen(true)}
                   className="p-2 rounded-xl transition-colors hover:bg-orange-100"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                  </svg>
                </button>
              )}
              
              {/* Vedic AI Model Dropdown - First */}
              <div className="relative" ref={modelDropdownRef}>
                <button
                  onClick={() => setModelDropdownOpen(!modelDropdownOpen)}
                   className="text-xl font-bold transition-all duration-200 flex items-center gap-2 text-amber-400 hover:text-amber-300 drop-shadow-lg"
                >
                  <span className="bg-gradient-to-r from-amber-400 to-orange-400 bg-clip-text text-transparent font-extrabold">VEDIC AI</span>
                  <svg 
                    className={`w-4 h-4 transition-transform ${modelDropdownOpen ? 'rotate-180' : ''} text-amber-400`} 
                    fill="none" 
                    stroke="currentColor" 
                    viewBox="0 0 24 24"
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                  </svg>
                </button>
                
                {modelDropdownOpen && (
                   <div className="absolute top-full left-0 mt-2 w-64 rounded-xl shadow-2xl z-50 bg-white border-2 border-amber-200 shadow-amber-200/50">
                    <div className="py-2">
                      <div className="px-4 py-2 text-xs font-medium uppercase tracking-wide border-b text-orange-600 border-orange-200">
                        Select Model
                      </div>
                      <button
                        onClick={() => {
                          setModel('vedic-ai-small')
                          setModelDropdownOpen(false)
                        }}
                         className={`w-full text-left px-4 py-3 text-sm transition-colors ${
                           model === 'vedic-ai-small' 
                             ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                         }`}
                      >
                        🧘 VedicAI-Small
                      </button>
                      <button
                        onClick={() => {
                          setModel('vedic-ai-base')
                          setModelDropdownOpen(false)
                        }}
                         className={`w-full text-left px-4 py-3 text-sm transition-colors ${
                           model === 'vedic-ai-base' 
                             ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                         }`}
                      >
                        🌿 VedicAI-Base
                      </button>
                      <button
                        onClick={() => {
                          setModel('vedic-ai-advanced')
                          setModelDropdownOpen(false)
                        }}
                         className={`w-full text-left px-4 py-3 text-sm transition-colors ${
                           model === 'vedic-ai-advanced' 
                             ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                         }`}
                      >
                        ⚡ VedicAI-Advanced
                      </button>
                      <button
                        onClick={() => {
                          setModel('vedic-ai-pro')
                          setModelDropdownOpen(false)
                        }}
                         className={`w-full text-left px-4 py-3 text-sm transition-colors ${
                           model === 'vedic-ai-pro' 
                             ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                         }`}
                      >
                        👑 VedicAI-Pro
                      </button>
                    </div>
                  </div>
                )}
              </div>

              {/* Backend Status Indicator */}
              <div className="flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${
                  isBackendAvailable 
                    ? 'bg-green-500 animate-pulse' 
                    : 'bg-red-500'
                }`}></div>
                <span className={`text-xs font-medium ${
                  isBackendAvailable 
                    ? 'text-green-600' 
                    : 'text-red-600'
                }`}>
                  {isBackendAvailable ? 'Backend Connected' : 'Offline Mode'}
                </span>
              </div>

              {/* Ayurveda Dropdown - Second */}
              <div className="relative" ref={dropdownRef}>
                <button
                  onClick={() => setDropdownOpen(!dropdownOpen)}
                   className="text-xl font-bold transition-all duration-200 flex items-center gap-2 text-amber-400 hover:text-amber-300 drop-shadow-lg"
                >
                  <span className="bg-gradient-to-r from-amber-400 to-orange-400 bg-clip-text text-transparent font-extrabold">AYURVEDA</span>
                  <svg 
                    className={`w-4 h-4 transition-transform ${dropdownOpen ? 'rotate-180' : ''} text-amber-400`} 
                    fill="none" 
                    stroke="currentColor" 
                    viewBox="0 0 24 24"
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                  </svg>
                </button>
                
                {dropdownOpen && (
                   <div className="absolute top-full left-0 mt-2 w-80 rounded-xl shadow-2xl z-50 max-h-60 overflow-y-auto bg-white border-2 border-amber-200 shadow-amber-200/50">
                    <div className="py-2">
                      {/* Search Bar in Dropdown */}
                      <div className="px-4 py-2 border-b border-orange-200">
                        <div className="relative">
                          <svg className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-orange-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                          </svg>
                          <input
                            type="text"
                            placeholder="Search Ayurveda types..."
                            className="w-full rounded-lg pl-10 pr-4 py-2 text-sm focus:outline-none focus:ring-2 focus:border-transparent transition-all bg-orange-50 border border-orange-300 text-gray-800 placeholder-orange-400 focus:ring-orange-500"
                          />
                        </div>
                      </div>
                      <button
                        onClick={() => {
                          setAyurvedaType('general-wellness')
                          setDropdownOpen(false)
                        }}
                         className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                           ayurvedaType === 'general-wellness' 
                             ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                         }`}
                      >
                        🌿 General Wellness
                      </button>
                      <button
                        onClick={() => {
                          setAyurvedaType('dosha-balance')
                          setDropdownOpen(false)
                        }}
                        className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                          ayurvedaType === 'dosha-balance' 
                            ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                        }`}
                      >
                        ⚖️ Dosha Balance
                      </button>
                      <button
                        onClick={() => {
                          setAyurvedaType('diet-nutrition')
                          setDropdownOpen(false)
                        }}
                        className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                          ayurvedaType === 'diet-nutrition' 
                            ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                        }`}
                      >
                        🥗 Diet & Nutrition
                      </button>
                      <button
                        onClick={() => {
                          setAyurvedaType('herbal-remedies')
                          setDropdownOpen(false)
                        }}
                        className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                          ayurvedaType === 'herbal-remedies' 
                            ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                        }`}
                      >
                        🌱 Herbal Remedies
                      </button>
                      <button
                        onClick={() => {
                          setAyurvedaType('yoga-meditation')
                          setDropdownOpen(false)
                        }}
                        className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                          ayurvedaType === 'yoga-meditation' 
                            ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                        }`}
                      >
                        🧘 Yoga & Meditation
                      </button>
                      <button
                        onClick={() => {
                          setAyurvedaType('panchakarma')
                          setDropdownOpen(false)
                        }}
                        className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                          ayurvedaType === 'panchakarma' 
                            ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                        }`}
                      >
                        🔄 Panchakarma
                      </button>
                      <button
                        onClick={() => {
                          setAyurvedaType('seasonal-care')
                          setDropdownOpen(false)
                        }}
                        className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                          ayurvedaType === 'seasonal-care' 
                            ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                        }`}
                      >
                        🌸 Seasonal Care
                      </button>
                      <button
                        onClick={() => {
                          setAyurvedaType('mental-health')
                          setDropdownOpen(false)
                        }}
                        className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                          ayurvedaType === 'mental-health' 
                            ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                        }`}
                      >
                        🧠 Mental Health
                      </button>
                      <button
                        onClick={() => {
                          setAyurvedaType('women-health')
                          setDropdownOpen(false)
                        }}
                        className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                          ayurvedaType === 'women-health' 
                            ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                        }`}
                      >
                        👩 Women's Health
                      </button>
                      <button
                        onClick={() => {
                          setAyurvedaType('children-health')
                          setDropdownOpen(false)
                        }}
                        className={`w-full text-left px-4 py-2 text-sm transition-colors ${
                          ayurvedaType === 'children-health' 
                            ? 'bg-orange-100'
                             : 'hover:bg-orange-50'
                        }`}
                      >
                        👶 Children's Health
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>
            
          <div className="flex items-center gap-4">
            </div>
          </div>
        </header>

        {/* Chat Area */}
         <main className="flex-1 overflow-y-auto bg-white">
          {!activeConversation ? (
            // Show centered message bar when no conversation is selected
            <div className={`flex ${hasStartedChat ? 'items-end justify-center pb-8' : 'items-center justify-center'} h-full`}>
              <div className="w-full max-w-6xl px-4">
                {/* Welcome Message - Only show if user hasn't started chatting */}
                {!hasStartedChat && (
                  <div className="text-center mb-8">
                    <div className="text-6xl mb-4">🧘</div>
                    <h2 className="text-3xl font-bold mb-3 text-gray-800">Welcome to Vedic AI</h2>
                    <p className="text-lg text-orange-600 mb-2">Your personal Ayurvedic wellness companion</p>
                    <p className="text-sm text-gray-600">Start typing below to begin your journey with ancient wisdom and modern insights</p>
                  </div>
                )}
                
                <div className="relative">
                  {/* File Attach Button - Moved to extreme left */}
                  <div className="absolute left-3 top-1/2 transform -translate-y-1/2">
                    <input
                      ref={fileInputRef}
                      type="file"
                      onChange={handleFileUpload}
                      className="hidden"
                      accept=".txt,.pdf,.doc,.docx,.jpg,.jpeg,.png,.gif"
                    />
                    <button
                      onClick={() => fileInputRef.current?.click()}
                       className="p-2 rounded-xl transition-colors hover:bg-amber-100 shadow-md shadow-amber-200/20"
                      title="Attach file"
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13" />
                      </svg>
                    </button>
                  </div>
                  
                  <textarea
                    ref={textareaRef}
                    value={input}
                  onChange={(e) => {
                    setInput(e.target.value)
                    autoResizeTextarea()
                  }}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault()
                        if (input.trim()) {
                          if (!activeConversation) {
                            addNewConversation()
                          }
                          handleSend()
                        }
                      }
                    }}
                  placeholder="Message Vedic AI..."
                   className="w-full border-2 rounded-3xl pl-12 pr-44 py-3 resize-none focus:outline-none focus:ring-2 min-h-[52px] max-h-32 bg-white border-amber-300 focus:ring-amber-400 shadow-lg shadow-amber-200/30"
                    rows={1}
                  disabled={isSending}
                />
                
                <div className="absolute right-3 bottom-3 flex items-center gap-2">
                  {/* Language Selector */}
                  <select
                    value={language}
                    onChange={(e) => setLanguage(e.target.value)}
                     className="border-2 rounded-xl px-3 py-1 text-xs focus:outline-none focus:ring-1 bg-white border-amber-300 text-amber-700 focus:ring-amber-400 min-w-[140px] shadow-md shadow-amber-200/20"
                  >
                    <option value="english">🇺🇸 English</option>
                    <option value="hindi">🇮🇳 Hindi</option>
                    <option value="sanskrit">🕉️ Sanskrit</option>
                    <option value="tamil">🇮🇳 Tamil</option>
                    <option value="telugu">🇮🇳 Telugu</option>
                    <option value="bengali">🇮🇳 Bengali</option>
                    <option value="gujarati">🇮🇳 Gujarati</option>
                    <option value="marathi">🇮🇳 Marathi</option>
                    <option value="punjabi">🇮🇳 Punjabi</option>
                    <option value="kannada">🇮🇳 Kannada</option>
                    <option value="malayalam">🇮🇳 Malayalam</option>
                    <option value="odia">🇮🇳 Odia</option>
                  </select>
                  
                  <button
                    onClick={() => {
                      if (input.trim()) {
                        if (!activeConversation) {
                          addNewConversation()
                        }
                        handleSend()
                      }
                    }}
                    disabled={!input.trim() || isSending}
                     className="p-2 rounded-xl disabled:opacity-50 disabled:cursor-not-allowed transition-colors bg-gradient-to-r from-amber-400 to-orange-400 hover:from-amber-500 hover:to-orange-500 shadow-lg shadow-amber-300/50"
                    title="Send message"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                    </svg>
                  </button>
                    </div>
                  </div>
              </div>
            </div>
          ) : activeConversation.messages.length === 0 ? (
            // Show centered message bar when conversation exists but no messages (only if user hasn't started chatting)
            !hasStartedChat ? (
              <div className="flex items-center justify-center h-full">
              <div className="w-full max-w-6xl px-4">
                {/* Welcome Message for New Conversation - Only show if user hasn't started chatting */}
                {!hasStartedChat && (
                  <div className="text-center mb-8">
                    <div className="text-6xl mb-4">🌿</div>
                    <h2 className="text-3xl font-bold mb-3 text-gray-800">Ready to Begin</h2>
                    <p className="text-lg text-orange-600 mb-2">Your new conversation is ready</p>
                    <p className="text-sm text-gray-600">Type your message below to start chatting with Vedic AI</p>
                  </div>
                )}
                
                <div className="relative">
                  {/* File Attach Button - Moved to extreme left */}
                  <div className="absolute left-3 top-1/2 transform -translate-y-1/2">
                    <input
                      ref={fileInputRef}
                      type="file"
                      onChange={handleFileUpload}
                      className="hidden"
                      accept=".txt,.pdf,.doc,.docx,.jpg,.jpeg,.png,.gif"
                    />
                    <button
                      onClick={() => fileInputRef.current?.click()}
                       className="p-2 rounded-xl transition-colors hover:bg-amber-100 shadow-md shadow-amber-200/20"
                      title="Attach file"
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13" />
                      </svg>
                    </button>
                  </div>
                  
                  <textarea
                    ref={textareaRef}
                    value={input}
                  onChange={(e) => {
                    setInput(e.target.value)
                    autoResizeTextarea()
                  }}
                    onKeyDown={handleKeyDown}
                  placeholder="Message Vedic AI..."
                   className="w-full border-2 rounded-3xl pl-12 pr-44 py-3 resize-none focus:outline-none focus:ring-2 min-h-[52px] max-h-32 bg-white border-amber-300 focus:ring-amber-400 shadow-lg shadow-amber-200/30"
                    rows={1}
                  disabled={isSending}
                />
                
                <div className="absolute right-3 bottom-3 flex items-center gap-2">
                  {/* Language Selector */}
                  <select
                    value={language}
                    onChange={(e) => setLanguage(e.target.value)}
                     className="border-2 rounded-xl px-3 py-1 text-xs focus:outline-none focus:ring-1 bg-white border-amber-300 text-amber-700 focus:ring-amber-400 min-w-[140px] shadow-md shadow-amber-200/20"
                  >
                    <option value="english">🇺🇸 English</option>
                    <option value="hindi">🇮🇳 Hindi</option>
                    <option value="sanskrit">🕉️ Sanskrit</option>
                    <option value="tamil">🇮🇳 Tamil</option>
                    <option value="telugu">🇮🇳 Telugu</option>
                    <option value="bengali">🇮🇳 Bengali</option>
                    <option value="gujarati">🇮🇳 Gujarati</option>
                    <option value="marathi">🇮🇳 Marathi</option>
                    <option value="punjabi">🇮🇳 Punjabi</option>
                    <option value="kannada">🇮🇳 Kannada</option>
                    <option value="malayalam">🇮🇳 Malayalam</option>
                    <option value="odia">🇮🇳 Odia</option>
                  </select>
                  
                  <button
                    onClick={handleSend}
                    disabled={!input.trim() || isSending}
                     className="p-2 rounded-xl disabled:opacity-50 disabled:cursor-not-allowed transition-colors bg-gradient-to-r from-amber-400 to-orange-400 hover:from-amber-500 hover:to-orange-500 shadow-lg shadow-amber-300/50"
                    title="Send message"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                    </svg>
                  </button>
                    </div>
                  </div>
              </div>
            </div>
            ) : (
              // When user has started chatting, just show empty chat area - message bar will be at bottom
              <div className="flex items-center justify-center h-full">
                <div className="text-center text-gray-500">
                  <div className="text-4xl mb-2">💬</div>
                  <p>Start a new conversation</p>
                </div>
              </div>
            )
          ) : (
            <div className="max-w-4xl mx-auto px-6 py-8">
              <div className="space-y-6">
                {activeConversation.messages.map((message, index) => (
                  <div
                    key={index}
                    className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div className={`flex gap-3 max-w-[80%] ${message.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
                      {/* Avatar */}
                      <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                        message.role === 'user' 
                          ? 'bg-blue-600' 
                          : 'bg-green-600'
                      }`}>
                        {message.role === 'user' ? (
                          <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
                          </svg>
                        ) : (
                          <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
                          </svg>
                        )}
                      </div>
                      
                      {/* Message Content */}
                       <div className={`rounded-2xl px-4 py-3 ${
                         message.role === 'user'
                           ? 'bg-orange-500 text-white'
                           : 'bg-white text-gray-800 border border-orange-200'
                       }`}>
                        <div className="whitespace-pre-wrap break-words">
                          {message.content}
                        </div>
                        {message.files && message.files.length > 0 && (
                          <div className="mt-2 pt-2 border-t border-orange-200">
                            {message.files.map((file, fileIndex) => (
                              <div key={fileIndex} className="text-sm text-orange-600">
                                📎 {file.name} ({(file.size / 1024).toFixed(1)} KB)
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
                
                {isSending && (
                  <div className="flex justify-start">
                    <div className="flex gap-3 max-w-[80%]">
                      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-green-600 flex items-center justify-center">
                        <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                          <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
                        </svg>
                      </div>
                       <div className="border rounded-2xl px-4 py-3 bg-white border-orange-200">
          <div className="flex items-center gap-2">
                          <div className="flex gap-1">
                            <div className="w-2 h-2 rounded-full animate-bounce bg-orange-400"></div>
                            <div className="w-2 h-2 rounded-full animate-bounce bg-orange-400" style={{animationDelay: '0.1s'}}></div>
                            <div className="w-2 h-2 rounded-full animate-bounce bg-orange-400" style={{animationDelay: '0.2s'}}></div>
                          </div>
                          <span className="text-sm text-orange-600">Vedic AI is thinking...</span>
                        </div>
                      </div>
          </div>
        </div>
                )}
                
                <div ref={messagesEndRef} />
              </div>
          </div>
          )}
        </main>

        {/* Message Composer - Show when there are messages OR when user has started chatting */}
        {activeConversation && (activeConversation.messages.length > 0 || hasStartedChat) && (
         <div className="border-t p-4 bg-white border-amber-200">
          <div className="max-w-6xl mx-auto">
            <div className="relative">
                {/* File Attach Button - Moved to extreme left */}
                <div className="absolute left-3 bottom-3">
                  <input
                    ref={fileInputRef}
                    type="file"
                    onChange={handleFileUpload}
                    className="hidden"
                    accept=".txt,.pdf,.doc,.docx,.jpg,.jpeg,.png,.gif"
                  />
                  <button
                    onClick={() => fileInputRef.current?.click()}
                     className="p-2 rounded-xl transition-colors hover:bg-orange-200"
                    title="Attach file"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13" />
                    </svg>
                  </button>
                </div>
                
                <textarea
                  ref={textareaRef}
                  value={input}
                onChange={(e) => {
                  setInput(e.target.value)
                  autoResizeTextarea()
                }}
                  onKeyDown={handleKeyDown}
                placeholder="Message Vedic AI..."
                 className="w-full border rounded-3xl pl-12 pr-44 py-3 resize-none focus:outline-none focus:ring-2 min-h-[52px] max-h-32 bg-white border-orange-300 focus:ring-orange-500"
                  rows={1}
                disabled={isSending}
              />
              
              <div className="absolute right-3 bottom-3 flex items-center gap-2">
                {/* Language Selector */}
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                   className="border rounded-xl px-3 py-1 text-xs focus:outline-none focus:ring-1 bg-orange-100 border-orange-300 focus:ring-orange-500 min-w-[140px]"
                >
                  <option value="english">🇺🇸 English</option>
                  <option value="hindi">🇮🇳 Hindi</option>
                  <option value="sanskrit">🕉️ Sanskrit</option>
                  <option value="tamil">🇮🇳 Tamil</option>
                  <option value="telugu">🇮🇳 Telugu</option>
                  <option value="bengali">🇮🇳 Bengali</option>
                  <option value="gujarati">🇮🇳 Gujarati</option>
                  <option value="marathi">🇮🇳 Marathi</option>
                  <option value="punjabi">🇮🇳 Punjabi</option>
                  <option value="kannada">🇮🇳 Kannada</option>
                  <option value="malayalam">🇮🇳 Malayalam</option>
                  <option value="odia">🇮🇳 Odia</option>
                </select>
                
                <button
                  onClick={handleSend}
                  disabled={!input.trim() || isSending}
                   className="p-2 rounded-xl disabled:opacity-50 disabled:cursor-not-allowed transition-colors bg-gradient-to-r from-amber-400 to-orange-400 hover:from-amber-500 hover:to-orange-500 shadow-lg shadow-amber-300/50"
                  title="Send message"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                  </svg>
                </button>
                  </div>
                </div>
          </div>
        </div>
        )}
      </div>

      {/* Search Modal */}
      {showSearchModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-96 max-w-[90vw]">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-800">Search Conversations</h3>
              <button 
                onClick={() => setShowSearchModal(false)}
                className="p-1 rounded-lg hover:bg-orange-100 transition-colors"
              >
                <svg className="w-5 h-5 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="relative mb-4">
              <svg className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-orange-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              <input
                type="text"
                placeholder="Search conversations..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full rounded-xl pl-10 pr-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:border-transparent transition-all bg-orange-50 border border-orange-300 text-gray-800 placeholder-orange-400 focus:ring-orange-500"
              />
            </div>
            <div className="max-h-60 overflow-y-auto">
              {filteredConversations.length > 0 ? (
                <div className="space-y-2">
                  {filteredConversations.map((conv) => (
                    <div
                      key={conv.id}
                      onClick={() => {
                        setActiveId(conv.id)
                        setShowSearchModal(false)
                      }}
                      className="p-3 rounded-lg hover:bg-orange-100 cursor-pointer transition-colors"
                    >
                      <h4 className="font-medium text-gray-800">{conv.title}</h4>
                      <p className="text-sm text-orange-600">{conv.messages.length} messages</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-center text-gray-500 py-4">No conversations found</p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Library Modal */}
      {showLibraryModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-96 max-w-[90vw]">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-800">Library</h3>
              <button 
                onClick={() => setShowLibraryModal(false)}
                className="p-1 rounded-lg hover:bg-orange-100 transition-colors"
              >
                <svg className="w-5 h-5 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <div className="space-y-3">
              <div className="p-4 rounded-lg bg-orange-50 border border-orange-200">
                <h4 className="font-medium text-gray-800 mb-2">Saved Prompts</h4>
                <p className="text-sm text-orange-600">Access your saved Ayurvedic prompts and templates</p>
              </div>
              <div className="p-4 rounded-lg bg-orange-50 border border-orange-200">
                <h4 className="font-medium text-gray-800 mb-2">Resources</h4>
                <p className="text-sm text-orange-600">Browse Ayurvedic knowledge base and references</p>
              </div>
              <div className="p-4 rounded-lg bg-orange-50 border border-orange-200">
                <h4 className="font-medium text-gray-800 mb-2">Templates</h4>
                <p className="text-sm text-orange-600">Use pre-built conversation templates</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Settings Modal */}
      {showSettingsModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl w-full max-w-4xl h-[80vh] max-h-[600px] flex overflow-hidden shadow-2xl">
            {/* Left Sidebar */}
            <div className="w-64 bg-gray-100 border-r border-amber-200 flex flex-col">
              {/* Header */}
              <div className="p-4 border-b border-amber-200">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-semibold text-gray-800">Settings</h3>
                  <button 
                    onClick={() => setShowSettingsModal(false)}
                    className="p-1 rounded-lg hover:bg-amber-100 transition-colors"
                  >
                    <svg className="w-5 h-5 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </div>
              </div>
              
              {/* Navigation Items */}
              <div className="flex-1 p-2">
                <nav className="space-y-1">
                  <button
                    onClick={() => setActiveSettingsTab('general')}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-3 ${
                      activeSettingsTab === 'general' 
                        ? 'bg-amber-100 text-amber-700 border border-amber-200' 
                        : 'text-gray-700 hover:bg-amber-50'
                    }`}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    </svg>
                    General
                  </button>
                  
                  <button
                    onClick={() => setActiveSettingsTab('notifications')}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-3 ${
                      activeSettingsTab === 'notifications' 
                        ? 'bg-amber-100 text-amber-700 border border-amber-200' 
                        : 'text-gray-700 hover:bg-amber-50'
                    }`}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-5 5v-5zM4.828 7l2.586 2.586a2 2 0 002.828 0L16.828 7m-12 12h16a2 2 0 002-2V7a2 2 0 00-2-2H4a2 2 0 00-2 2v10a2 2 0 002 2z" />
                    </svg>
                    Notifications
                  </button>
                  
                  <button
                    onClick={() => setActiveSettingsTab('personalization')}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-3 ${
                      activeSettingsTab === 'personalization' 
                        ? 'bg-amber-100 text-amber-700 border border-amber-200' 
                        : 'text-gray-700 hover:bg-amber-50'
                    }`}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    Personalization
                  </button>
                  
                  <button
                    onClick={() => setActiveSettingsTab('connected-apps')}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-3 ${
                      activeSettingsTab === 'connected-apps' 
                        ? 'bg-amber-100 text-amber-700 border border-amber-200' 
                        : 'text-gray-700 hover:bg-amber-50'
                    }`}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
                    </svg>
                    Connected apps
                  </button>
                  
                  <button
                    onClick={() => setActiveSettingsTab('data-controls')}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-3 ${
                      activeSettingsTab === 'data-controls' 
                        ? 'bg-amber-100 text-amber-700 border border-amber-200' 
                        : 'text-gray-700 hover:bg-amber-50'
                    }`}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4" />
                    </svg>
                    Data controls
                  </button>
                  
                  <button
                    onClick={() => setActiveSettingsTab('security')}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-3 ${
                      activeSettingsTab === 'security' 
                        ? 'bg-amber-100 text-amber-700 border border-amber-200' 
                        : 'text-gray-700 hover:bg-amber-50'
                    }`}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                    </svg>
                    Security
                  </button>
                  
                  <button
                    onClick={() => setActiveSettingsTab('account')}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-3 ${
                      activeSettingsTab === 'account' 
                        ? 'bg-amber-100 text-amber-700 border border-amber-200' 
                        : 'text-gray-700 hover:bg-amber-50'
                    }`}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                    </svg>
                    Account
                  </button>
                </nav>
              </div>
            </div>
            
            {/* Right Content Area */}
            <div className="flex-1 bg-white overflow-y-auto">
              <div className="p-6">
                {/* General Settings */}
                {activeSettingsTab === 'general' && (
                  <div>
                    <h2 className="text-2xl font-bold text-gray-800 mb-6">General</h2>
                    <div className="space-y-6">
                      {/* Theme */}
                      <div className="border-b border-gray-200 pb-4">
                        <label className="block text-sm font-medium text-gray-800 mb-2">Theme</label>
                        <select className="w-full max-w-xs bg-white border border-amber-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 focus:border-transparent">
                          <option>System</option>
                          <option>Light</option>
                          <option>Dark</option>
                        </select>
                      </div>
                      
                      {/* Accent Color */}
                      <div className="border-b border-gray-200 pb-4">
                        <label className="block text-sm font-medium text-gray-800 mb-2">Accent color</label>
                        <div className="flex items-center gap-3">
                          <div className="w-4 h-4 bg-amber-400 rounded-full border border-gray-300"></div>
                          <select className="bg-white border border-amber-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 focus:border-transparent">
                            <option>Default</option>
                            <option>Blue</option>
                            <option>Green</option>
                            <option>Purple</option>
                          </select>
                        </div>
                      </div>
                      
                      {/* Language */}
                      <div className="border-b border-gray-200 pb-4">
                        <label className="block text-sm font-medium text-gray-800 mb-2">Language</label>
                        <select
                          value={language}
                          onChange={(e) => setLanguage(e.target.value)}
                          className="w-full max-w-xs bg-white border border-amber-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 focus:border-transparent"
                        >
                          <option value="auto">Auto-detect</option>
                          <option value="english">🇺🇸 English</option>
                          <option value="hindi">🇮🇳 Hindi</option>
                          <option value="sanskrit">🕉️ Sanskrit</option>
                          <option value="tamil">🇮🇳 Tamil</option>
                          <option value="telugu">🇮🇳 Telugu</option>
                          <option value="bengali">🇮🇳 Bengali</option>
                          <option value="gujarati">🇮🇳 Gujarati</option>
                          <option value="marathi">🇮🇳 Marathi</option>
                          <option value="punjabi">🇮🇳 Punjabi</option>
                          <option value="kannada">🇮🇳 Kannada</option>
                          <option value="malayalam">🇮🇳 Malayalam</option>
                          <option value="odia">🇮🇳 Odia</option>
                        </select>
                      </div>
                      
                      {/* Spoken Language */}
                      <div className="border-b border-gray-200 pb-4">
                        <label className="block text-sm font-medium text-gray-800 mb-2">Spoken language</label>
                        <select className="w-full max-w-xs bg-white border border-amber-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 focus:border-transparent">
                          <option>Auto-detect</option>
                          <option>English</option>
                          <option>Hindi</option>
                          <option>Sanskrit</option>
                        </select>
                        <p className="text-sm text-gray-500 mt-2">For best results, select the language you mainly speak. If it's not listed, it may still be supported via auto-detection.</p>
                      </div>
                      
                      {/* Voice */}
                      <div className="border-b border-gray-200 pb-4">
                        <label className="block text-sm font-medium text-gray-800 mb-2">Voice</label>
                        <div className="flex items-center gap-3">
                          <button className="bg-amber-100 hover:bg-amber-200 text-amber-700 px-3 py-1 rounded text-sm transition-colors">
                            Play
                          </button>
                          <select className="bg-white border border-amber-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 focus:border-transparent">
                            <option>Cove</option>
                            <option>Nova</option>
                            <option>Shimmer</option>
                          </select>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* Notifications Settings */}
                {activeSettingsTab === 'notifications' && (
                  <div>
                    <h2 className="text-2xl font-bold text-gray-800 mb-6">Notifications</h2>
                    <div className="space-y-6">
                      {/* Responses Section */}
                      <div className="border-b border-gray-200 pb-6">
                        <div className="flex items-center justify-between">
                          <div>
                            <h3 className="text-lg font-semibold text-gray-800 mb-1">Responses</h3>
                            <p className="text-sm text-gray-600">Get notified when Vedic AI responds to requests that take time, like research or image generation.</p>
                          </div>
                          <select className="bg-white border border-amber-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 focus:border-transparent min-w-[100px]">
                            <option>Push</option>
                            <option>Email</option>
                            <option>None</option>
                          </select>
                        </div>
                      </div>
                      
                      {/* Tasks Section */}
                      <div className="border-b border-gray-200 pb-6">
                        <div className="flex items-center justify-between">
                          <div>
                            <h3 className="text-lg font-semibold text-gray-800 mb-1">Tasks</h3>
                            <p className="text-sm text-gray-600">Get notified when tasks you've created have updates.</p>
                            <a href="#" className="text-sm text-amber-600 hover:text-amber-700 underline">Manage tasks</a>
                          </div>
                          <select className="bg-white border border-amber-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 focus:border-transparent min-w-[120px]">
                            <option>Push, Email</option>
                            <option>Push</option>
                            <option>Email</option>
                            <option>None</option>
                          </select>
                        </div>
                      </div>
                      
                      {/* Email Notifications */}
                      <div className="border-b border-gray-200 pb-4">
                        <label className="block text-sm font-medium text-gray-800 mb-2">Email notifications</label>
                        <div className="flex items-center gap-3">
                          <input type="checkbox" className="rounded border-amber-300 text-amber-600 focus:ring-amber-400" />
                          <span className="text-sm text-gray-700">Receive email updates about new features and Ayurvedic insights</span>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* Personalization Settings */}
                {activeSettingsTab === 'personalization' && (
                  <div>
                    <h2 className="text-2xl font-bold text-gray-800 mb-6">Personalization</h2>
                    <div className="space-y-6">
                      {/* Custom Instructions */}
                      <div className="border-b border-gray-200 pb-6">
                        <div className="flex items-center justify-between">
                          <div>
                            <h3 className="text-lg font-semibold text-gray-800 mb-1">Custom instructions</h3>
                            <p className="text-sm text-gray-600">Provide specific instructions for how Vedic AI should respond to your queries.</p>
                          </div>
                          <div className="flex items-center gap-2">
                            <span className="text-sm text-amber-600 font-medium">On</span>
                            <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                            </svg>
                          </div>
                        </div>
                      </div>
                      
                      {/* Memory Section */}
                      <div className="border-b border-gray-200 pb-6">
                        <div className="flex items-center gap-2 mb-4">
                          <h3 className="text-lg font-semibold text-gray-800">Memory</h3>
                          <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                          </svg>
                        </div>
                        
                        <div className="space-y-4">
                          {/* Reference saved memories */}
                          <div className="flex items-center justify-between">
                            <div>
                              <h4 className="text-sm font-medium text-gray-800">Reference saved memories</h4>
                              <p className="text-sm text-gray-600">Let Vedic AI save and use memories when responding.</p>
                            </div>
                            <label className="relative inline-flex items-center cursor-pointer">
                              <input type="checkbox" className="sr-only peer" defaultChecked />
                              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-amber-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
                            </label>
                          </div>
                          
                          {/* Reference chat history */}
                          <div className="flex items-center justify-between">
                            <div>
                              <h4 className="text-sm font-medium text-gray-800">Reference chat history</h4>
                              <p className="text-sm text-gray-600">Let Vedic AI reference recent conversations when responding.</p>
                            </div>
                            <label className="relative inline-flex items-center cursor-pointer">
                              <input type="checkbox" className="sr-only peer" defaultChecked />
                              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-amber-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
                            </label>
                          </div>
                          
                          {/* Manage memories */}
                          <div className="flex items-center justify-between">
                            <h4 className="text-sm font-medium text-gray-800">Manage memories</h4>
                            <button className="bg-gray-700 hover:bg-gray-600 text-white text-sm px-4 py-2 rounded transition-colors">
                              Manage
                            </button>
                          </div>
                          
                          {/* Memory status alert */}
                          <div className="bg-red-50 border border-red-200 rounded-lg p-3 flex items-center gap-2">
                            <svg className="w-5 h-5 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
                            </svg>
                            <span className="text-sm text-red-700 font-medium">100% full</span>
                          </div>
                          
                          {/* Footer text */}
                          <p className="text-xs text-gray-500">
                            Vedic AI may use Memory to personalize queries to search providers, such as Bing.{' '}
                            <a href="#" className="text-amber-600 hover:text-amber-700 underline">Learn more</a>
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* Connected Apps Settings */}
                {activeSettingsTab === 'connected-apps' && (
                  <div>
                    <h2 className="text-2xl font-bold text-gray-800 mb-6">Connected apps</h2>
                    <div className="space-y-6">
                      {/* Google Apps */}
                      <div className="border-b border-gray-200 pb-6">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            <div className="w-8 h-8 bg-blue-500 rounded flex items-center justify-center">
                              <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 24 24">
                                <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                                <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                                <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
                                <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
                              </svg>
                            </div>
                            <div>
                              <h3 className="text-sm font-medium text-gray-800">Google Apps</h3>
                              <p className="text-xs text-gray-600">Gmail, Drive, Calendar, Docs</p>
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <span className="text-xs text-green-600 font-medium">Connected</span>
                            <button className="text-xs text-gray-500 hover:text-gray-700">Disconnect</button>
                          </div>
                        </div>
                      </div>
                      
                      {/* Microsoft Apps */}
                      <div className="border-b border-gray-200 pb-6">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            <div className="w-8 h-8 bg-blue-600 rounded flex items-center justify-center">
                              <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 24 24">
                                <path d="M11.4 24H0V12.6h11.4V24zM24 24H12.6V12.6H24V24zM11.4 11.4H0V0h11.4v11.4zM24 11.4H12.6V0H24v11.4z"/>
                              </svg>
                            </div>
                            <div>
                              <h3 className="text-sm font-medium text-gray-800">Microsoft 365</h3>
                              <p className="text-xs text-gray-600">Outlook, OneDrive, Word, Excel</p>
                            </div>
                          </div>
                          <button className="bg-amber-600 hover:bg-amber-700 text-white text-xs px-3 py-1 rounded transition-colors">
                            Connect
                          </button>
                        </div>
                      </div>
                      
                      {/* Slack */}
                      <div className="border-b border-gray-200 pb-6">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            <div className="w-8 h-8 bg-purple-600 rounded flex items-center justify-center">
                              <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 24 24">
                                <path d="M5.042 15.165a2.528 2.528 0 0 1-2.52-2.523c0-1.393 1.127-2.52 2.52-2.52h2.52v2.52c0 1.393-1.127 2.523-2.52 2.523zM6.313 15.165c0-1.393 1.127-2.523 2.52-2.523s2.52 1.13 2.52 2.523v6.313c0 1.393-1.127 2.523-2.52 2.523s-2.52-1.13-2.52-2.523v-6.313zM8.833 5.042a2.528 2.528 0 0 1-2.52-2.52c0-1.393 1.127-2.52 2.52-2.52s2.52 1.127 2.52 2.52v2.52H8.833zM8.833 6.313c1.393 0 2.52 1.127 2.52 2.52s-1.127 2.52-2.52 2.52H2.52c-1.393 0-2.52-1.127-2.52-2.52s1.127-2.52 2.52-2.52h6.313zM18.958 8.833c1.393 0 2.523 1.127 2.523 2.52s-1.13 2.52-2.523 2.52h-2.52v-2.52c0-1.393 1.127-2.52 2.52-2.52zM17.687 8.833c0-1.393-1.127-2.52-2.52-2.52s-2.523 1.127-2.523 2.52v6.313c0 1.393 1.13 2.523 2.523 2.523s2.52-1.13 2.52-2.523V8.833zM15.167 18.958c1.393 0 2.52 1.127 2.52 2.523 0 1.393-1.127 2.52-2.52 2.52s-2.52-1.127-2.52-2.52v-2.52h2.52zM15.167 17.687c-1.393 0-2.52-1.127-2.52-2.52s1.127-2.52 2.52-2.52h6.313c1.393 0 2.523 1.127 2.523 2.52s-1.13 2.52-2.523 2.52h-6.313z"/>
                              </svg>
                            </div>
                            <div>
                              <h3 className="text-sm font-medium text-gray-800">Slack</h3>
                              <p className="text-xs text-gray-600">Team communication</p>
                            </div>
                          </div>
                          <button className="bg-amber-600 hover:bg-amber-700 text-white text-xs px-3 py-1 rounded transition-colors">
                            Connect
                          </button>
                        </div>
                      </div>
                      
                      {/* Zapier */}
                      <div className="border-b border-gray-200 pb-6">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            <div className="w-8 h-8 bg-orange-500 rounded flex items-center justify-center">
                              <span className="text-white text-xs font-bold">Z</span>
                            </div>
                            <div>
                              <h3 className="text-sm font-medium text-gray-800">Zapier</h3>
                              <p className="text-xs text-gray-600">Automation platform</p>
                            </div>
                          </div>
                          <button className="bg-amber-600 hover:bg-amber-700 text-white text-xs px-3 py-1 rounded transition-colors">
                            Connect
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* Data Controls Settings */}
                {activeSettingsTab === 'data-controls' && (
                  <div>
                    <h2 className="text-2xl font-bold text-gray-800 mb-6">Data controls</h2>
                    <div className="space-y-6">
                      {/* Improve the model for everyone */}
                      <div className="border-b border-gray-200 pb-4">
                        <div className="flex items-center justify-between">
                          <h3 className="text-sm font-medium text-gray-800">Improve the model for everyone</h3>
                          <div className="flex items-center gap-2">
                            <span className="text-sm text-amber-600 font-medium">On</span>
                            <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                            </svg>
                          </div>
                        </div>
                      </div>
                      
                      {/* Shared links */}
                      <div className="border-b border-gray-200 pb-4">
                        <div className="flex items-center justify-between">
                          <h3 className="text-sm font-medium text-gray-800">Shared links</h3>
                          <button className="bg-gray-700 hover:bg-gray-600 text-white text-sm px-4 py-2 rounded transition-colors">
                            Manage
                          </button>
                        </div>
                      </div>
                      
                      {/* Archived chats */}
                      <div className="border-b border-gray-200 pb-4">
                        <div className="flex items-center justify-between">
                          <h3 className="text-sm font-medium text-gray-800">Archived chats</h3>
                          <button className="bg-gray-700 hover:bg-gray-600 text-white text-sm px-4 py-2 rounded transition-colors">
                            Manage
                          </button>
                        </div>
                      </div>
                      
                      {/* Archive all chats */}
                      <div className="border-b border-gray-200 pb-4">
                        <div className="flex items-center justify-between">
                          <h3 className="text-sm font-medium text-gray-800">Archive all chats</h3>
                          <button className="bg-gray-700 hover:bg-gray-600 text-white text-sm px-4 py-2 rounded transition-colors">
                            Archive all
                          </button>
                        </div>
                      </div>
                      
                      {/* Delete all chats */}
                      <div className="border-b border-gray-200 pb-4">
                        <div className="flex items-center justify-between">
                          <h3 className="text-sm font-medium text-gray-800">Delete all chats</h3>
                          <button className="bg-red-600 hover:bg-red-700 text-white text-sm px-4 py-2 rounded transition-colors">
                            Delete all
                          </button>
                        </div>
                      </div>
                      
                      {/* Export data */}
                      <div className="border-b border-gray-200 pb-4">
                        <div className="flex items-center justify-between">
                          <h3 className="text-sm font-medium text-gray-800">Export data</h3>
                          <button className="bg-gray-700 hover:bg-gray-600 text-white text-sm px-4 py-2 rounded transition-colors">
                            Export
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* Security Settings */}
                {activeSettingsTab === 'security' && (
                  <div>
                    <h2 className="text-2xl font-bold text-gray-800 mb-6">Security</h2>
                    <div className="space-y-6">
                      {/* Multi-factor authentication */}
                      <div className="border-b border-gray-200 pb-4">
                        <div className="flex items-center justify-between">
                          <div className="flex-1">
                            <h3 className="text-sm font-medium text-gray-800 mb-1">Multi-factor authentication</h3>
                            <p className="text-sm text-gray-600">Require an extra security challenge when logging in. If you are unable to pass this challenge, you will have the option to recover your account via email.</p>
                          </div>
                          <label className="relative inline-flex items-center cursor-pointer ml-4">
                            <input type="checkbox" className="sr-only peer" />
                            <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-amber-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
                          </label>
                        </div>
                      </div>
                      
                      {/* Log out of this device */}
                      <div className="border-b border-gray-200 pb-4">
                        <div className="flex items-center justify-between">
                          <div>
                            <h3 className="text-sm font-medium text-gray-800">Log out of this device</h3>
                            <p className="text-sm text-gray-600">Log out of this device</p>
                          </div>
                          <button className="bg-gray-700 hover:bg-gray-600 text-white text-sm px-4 py-2 rounded transition-colors">
                            Log out
                          </button>
                        </div>
                      </div>
                      
                      {/* Log out of all devices */}
                      <div className="border-b border-gray-200 pb-4">
                        <div className="flex items-center justify-between">
                          <div>
                            <h3 className="text-sm font-medium text-gray-800">Log out of all devices</h3>
                            <p className="text-sm text-gray-600">Log out of all active sessions across all devices, including your current session. It may take up to 30 minutes for other devices to be logged out.</p>
                          </div>
                          <button className="border border-red-600 text-red-600 hover:bg-red-50 text-sm px-4 py-2 rounded transition-colors">
                            Log out all
                          </button>
                        </div>
                      </div>
                      
                      {/* Secure sign in with Vedic AI */}
                      <div className="border-b border-gray-200 pb-4">
                        <div className="flex items-center justify-between">
                          <div className="flex-1">
                            <h3 className="text-sm font-medium text-gray-800">Secure sign in with Vedic AI</h3>
                            <p className="text-sm text-gray-600">
                              Sign in to websites and apps across the internet with the trusted security of Vedic AI.{' '}
                              <a href="#" className="text-amber-600 hover:text-amber-700 underline">Learn more</a>
                            </p>
                            <div className="bg-gray-100 border border-gray-300 rounded-lg p-3 mt-2">
                              <p className="text-sm text-gray-600">
                                You haven't used Vedic AI to sign into any websites or apps yet. Once you do, they'll show up here.
                              </p>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* Account Settings */}
                {activeSettingsTab === 'account' && (
                  <div>
                    <h2 className="text-2xl font-bold text-gray-800 mb-6">Account</h2>
                    <div className="space-y-8">
                      {/* Get Vedic AI Pro Section */}
                      <div className="border-b border-gray-200 pb-6">
                        <div className="flex items-center justify-between mb-4">
                          <h3 className="text-lg font-semibold text-gray-800">Get Vedic AI Pro</h3>
                          <button className="bg-gradient-to-r from-amber-400 to-orange-400 hover:from-amber-500 hover:to-orange-500 text-white px-6 py-2 rounded-lg transition-colors">
                            Upgrade
                          </button>
                        </div>
                        <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                          <h4 className="font-semibold text-gray-800 mb-3">Get everything in Free, and more.</h4>
                          <ul className="space-y-2 text-sm text-gray-700">
                            <li className="flex items-center gap-2">
                              <svg className="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                              </svg>
                              Everything in Free
                            </li>
                            <li className="flex items-center gap-2">
                              <svg className="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                              </svg>
                              Extended access to our flagship model VedicAI-Pro
                            </li>
                            <li className="flex items-center gap-2">
                              <svg className="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                              </svg>
                              Extended access to image generation
                            </li>
                            <li className="flex items-center gap-2">
                              <svg className="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                              </svg>
                              Extended access to file uploads
                            </li>
                            <li className="flex items-center gap-2">
                              <svg className="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                              </svg>
                              Extended access to advanced data analysis
                            </li>
                            <li className="flex items-center gap-2">
                              <svg className="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                              </svg>
                              Longer memory for more personalized responses
                            </li>
                          </ul>
                        </div>
                      </div>
                      
                      {/* Delete account */}
                      <div className="border-b border-gray-200 pb-6">
                        <div className="flex items-center justify-between">
                          <h3 className="text-lg font-semibold text-gray-800">Delete account</h3>
                          <button className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded transition-colors">
                            Delete
                          </button>
                        </div>
                      </div>
                      
                      {/* GPT builder profile */}
                      <div>
                        <h3 className="text-lg font-semibold text-gray-800 mb-2">Vedic AI builder profile</h3>
                        <p className="text-sm text-gray-600 mb-4">Personalize your builder profile to connect with users of your Vedic AI assistants. These settings apply to publicly shared assistants.</p>
                        
                        {/* GPT Profile Card */}
                        <div className="bg-gray-50 border border-gray-200 rounded-lg p-6 mb-6 relative">
                          <div className="text-center">
                            <div className="w-12 h-12 bg-gradient-to-br from-amber-400 to-orange-500 rounded-lg mx-auto mb-3 flex items-center justify-center">
                              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
                              </svg>
                            </div>
                            <h4 className="font-semibold text-gray-800 mb-1">VedicWellnessGPT</h4>
                            <p className="text-sm text-gray-600 flex items-center justify-center gap-1">
                              By community builder
                              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                              </svg>
                            </p>
                          </div>
                          <button className="absolute top-4 right-4 bg-gray-700 hover:bg-gray-600 text-white text-sm px-3 py-1 rounded transition-colors">
                            Preview
                          </button>
                        </div>
                        
                        {/* Verification Banner */}
                        <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 mb-6 flex items-start gap-3">
                          <svg className="w-5 h-5 text-amber-600 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                          </svg>
                          <div>
                            <p className="text-sm text-amber-800">
                              <strong>Complete verification to publish Vedic AI assistants to everyone.</strong> Verify your identity by adding billing details or verifying ownership of a public domain name.
                            </p>
                          </div>
                        </div>
                        
                        {/* Links Section */}
                        <div className="space-y-4 mb-6">
                          <h4 className="font-medium text-gray-800">Links</h4>
                          
                          {/* Website */}
                          <div className="flex items-center justify-between">
                            <div className="flex items-center gap-3">
                              <svg className="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9v-9m0-9v9" />
                              </svg>
                              <span className="text-sm text-gray-700">Website</span>
                            </div>
                            <select className="bg-white border border-gray-300 rounded px-3 py-1 text-sm">
                              <option>Select a domain</option>
                              <option>example.com</option>
                            </select>
                          </div>
                          
                          {/* LinkedIn */}
                          <div className="flex items-center justify-between">
                            <div className="flex items-center gap-3">
                              <div className="w-4 h-4 bg-blue-600 rounded flex items-center justify-center">
                                <span className="text-white text-xs font-bold">in</span>
                              </div>
                              <span className="text-sm text-gray-700">LinkedIn</span>
                            </div>
                            <button className="bg-gray-700 hover:bg-gray-600 text-white text-sm px-3 py-1 rounded transition-colors">
                              Add
                            </button>
                          </div>
                          
                          {/* GitHub */}
                          <div className="flex items-center justify-between">
                            <div className="flex items-center gap-3">
                              <svg className="w-4 h-4 text-gray-800" fill="currentColor" viewBox="0 0 24 24">
                                <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                              </svg>
                              <span className="text-sm text-gray-700">GitHub</span>
                            </div>
                            <button className="bg-gray-700 hover:bg-gray-600 text-white text-sm px-3 py-1 rounded transition-colors">
                              Add
                            </button>
                          </div>
                          
                          {/* X (Twitter) */}
                          <div className="flex items-center justify-between">
                            <div className="flex items-center gap-3">
                              <svg className="w-4 h-4 text-gray-800" fill="currentColor" viewBox="0 0 24 24">
                                <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>
                              </svg>
                              <span className="text-sm text-gray-700">X</span>
                            </div>
                            <button className="bg-gray-700 hover:bg-gray-600 text-white text-sm px-3 py-1 rounded transition-colors">
                              Add
                            </button>
                          </div>
                        </div>
                        
                        {/* Email Section */}
                        <div className="space-y-4">
                          <h4 className="font-medium text-gray-800">Email</h4>
                          
                          <div className="flex items-center gap-3">
                            <svg className="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 4.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                            </svg>
                            <span className="text-sm text-gray-700">user@example.com</span>
                          </div>
                          
                          <div className="flex items-center gap-3">
                            <input type="checkbox" className="rounded border-gray-300 text-amber-600 focus:ring-amber-400" />
                            <span className="text-sm text-gray-700">Receive feedback emails</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
                
                {/* Other tabs placeholder */}
                {activeSettingsTab !== 'general' && activeSettingsTab !== 'notifications' && activeSettingsTab !== 'personalization' && activeSettingsTab !== 'connected-apps' && activeSettingsTab !== 'data-controls' && activeSettingsTab !== 'security' && activeSettingsTab !== 'account' && (
                  <div>
                    <h2 className="text-2xl font-bold text-gray-800 mb-6 capitalize">{activeSettingsTab.replace('-', ' ')}</h2>
                    <p className="text-gray-600">Settings for {activeSettingsTab.replace('-', ' ')} will be available soon.</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

    </div>
  )
}