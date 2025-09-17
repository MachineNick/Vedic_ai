"""
Vedic GPT model architecture and configuration.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Optional, Tuple, Dict, Any
from dataclasses import dataclass
from transformers import PreTrainedModel, PretrainedConfig
from transformers.modeling_outputs import CausalLMOutputWithPast
from config.settings import get_settings
from utils.logger import get_logger

logger = get_logger("vedic_gpt")


@dataclass
class VedicGPTConfig(PretrainedConfig):
    """Configuration class for Vedic GPT model."""
    
    model_type: str = "vedic-gpt"
    
    # Model architecture
    vocab_size: int = 50000
    n_positions: int = 512
    n_ctx: int = 512
    n_embd: int = 512
    n_layer: int = 12
    n_head: int = 8
    n_inner: Optional[int] = None
    
    # Regularization
    resid_pdrop: float = 0.1
    embd_pdrop: float = 0.1
    attn_pdrop: float = 0.1
    layer_norm_epsilon: float = 1e-5
    
    # Initialization
    initializer_range: float = 0.02
    
    # Vedic-specific parameters
    use_vedic_embeddings: bool = True
    vedic_context_length: int = 256
    language_embedding_size: int = 64
    
    def __post_init__(self):
        """Post-initialization processing."""
        if self.n_inner is None:
            self.n_inner = 4 * self.n_embd


class VedicEmbedding(nn.Module):
    """Enhanced embedding layer with language and context embeddings."""
    
    def __init__(self, config: VedicGPTConfig):
        super().__init__()
        self.config = config
        
        # Token embeddings
        self.token_embeddings = nn.Embedding(config.vocab_size, config.n_embd)
        
        # Position embeddings
        self.position_embeddings = nn.Embedding(config.n_positions, config.n_embd)
        
        # Language embeddings (for Sanskrit, Hindi, English)
        self.language_embeddings = nn.Embedding(3, config.language_embedding_size)
        
        # Context embeddings (for different Vedic contexts)
        self.context_embeddings = nn.Embedding(10, config.language_embedding_size)
        
        # Dropout
        self.dropout = nn.Dropout(config.embd_pdrop)
        
        # Layer norm
        self.layer_norm = nn.LayerNorm(config.n_embd, eps=config.layer_norm_epsilon)
        
    def forward(
        self,
        input_ids: torch.Tensor,
        language_ids: Optional[torch.Tensor] = None,
        context_ids: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Forward pass through embedding layer.
        
        Args:
            input_ids: Token IDs
            language_ids: Language IDs (0=Sanskrit, 1=Hindi, 2=English)
            context_ids: Context IDs for different Vedic contexts
            
        Returns:
            Embedded representations
        """
        seq_length = input_ids.size(1)
        position_ids = torch.arange(seq_length, device=input_ids.device).unsqueeze(0)
        
        # Token embeddings
        token_embeds = self.token_embeddings(input_ids)
        
        # Position embeddings
        position_embeds = self.position_embeddings(position_ids)
        
        # Combine token and position embeddings
        embeddings = token_embeds + position_embeds
        
        # Add language embeddings if provided
        if language_ids is not None:
            lang_embeds = self.language_embeddings(language_ids)
            # Project language embeddings to match token embedding dimension
            lang_embeds = F.linear(lang_embeds, torch.randn(self.config.n_embd, self.config.language_embedding_size))
            embeddings = embeddings + lang_embeds
        
        # Add context embeddings if provided
        if context_ids is not None:
            context_embeds = self.context_embeddings(context_ids)
            # Project context embeddings to match token embedding dimension
            context_embeds = F.linear(context_embeds, torch.randn(self.config.n_embd, self.config.language_embedding_size))
            embeddings = embeddings + context_embeds
        
        # Apply layer norm and dropout
        embeddings = self.layer_norm(embeddings)
        embeddings = self.dropout(embeddings)
        
        return embeddings


class VedicAttention(nn.Module):
    """Multi-head attention with Vedic-specific modifications."""
    
    def __init__(self, config: VedicGPTConfig):
        super().__init__()
        self.config = config
        
        # Attention parameters
        self.n_head = config.n_head
        self.n_embd = config.n_embd
        self.head_dim = config.n_embd // config.n_head
        
        # Query, Key, Value projections
        self.c_attn = nn.Linear(config.n_embd, 3 * config.n_embd)
        
        # Output projection
        self.c_proj = nn.Linear(config.n_embd, config.n_embd)
        
        # Dropout
        self.attn_dropout = nn.Dropout(config.attn_pdrop)
        self.resid_dropout = nn.Dropout(config.resid_pdrop)
        
        # Layer norm
        self.layer_norm = nn.LayerNorm(config.n_embd, eps=config.layer_norm_epsilon)
        
    def forward(
        self,
        x: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Forward pass through attention layer.
        
        Args:
            x: Input embeddings
            attention_mask: Attention mask
            
        Returns:
            Attention output
        """
        batch_size, seq_length, n_embd = x.size()
        
        # Apply layer norm
        x_norm = self.layer_norm(x)
        
        # Compute Q, K, V
        qkv = self.c_attn(x_norm)
        q, k, v = qkv.split(n_embd, dim=2)
        
        # Reshape for multi-head attention
        q = q.view(batch_size, seq_length, self.n_head, self.head_dim).transpose(1, 2)
        k = k.view(batch_size, seq_length, self.n_head, self.head_dim).transpose(1, 2)
        v = v.view(batch_size, seq_length, self.n_head, self.head_dim).transpose(1, 2)
        
        # Compute attention scores
        attn_scores = torch.matmul(q, k.transpose(-2, -1)) / (self.head_dim ** 0.5)
        
        # Apply attention mask
        if attention_mask is not None:
            attn_scores = attn_scores.masked_fill(attention_mask == 0, -1e9)
        
        # Apply causal mask
        causal_mask = torch.tril(torch.ones(seq_length, seq_length, device=x.device))
        attn_scores = attn_scores.masked_fill(causal_mask == 0, -1e9)
        
        # Apply softmax and dropout
        attn_weights = F.softmax(attn_scores, dim=-1)
        attn_weights = self.attn_dropout(attn_weights)
        
        # Apply attention to values
        attn_output = torch.matmul(attn_weights, v)
        
        # Reshape and project
        attn_output = attn_output.transpose(1, 2).contiguous().view(
            batch_size, seq_length, n_embd
        )
        attn_output = self.c_proj(attn_output)
        attn_output = self.resid_dropout(attn_output)
        
        # Residual connection
        return x + attn_output


class VedicMLP(nn.Module):
    """Feed-forward network with Vedic-specific modifications."""
    
    def __init__(self, config: VedicGPTConfig):
        super().__init__()
        self.config = config
        
        # MLP layers
        self.c_fc = nn.Linear(config.n_embd, config.n_inner)
        self.c_proj = nn.Linear(config.n_inner, config.n_embd)
        
        # Activation
        self.act = nn.GELU()
        
        # Dropout
        self.dropout = nn.Dropout(config.resid_pdrop)
        
        # Layer norm
        self.layer_norm = nn.LayerNorm(config.n_embd, eps=config.layer_norm_epsilon)
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass through MLP layer.
        
        Args:
            x: Input embeddings
            
        Returns:
            MLP output
        """
        # Apply layer norm
        x_norm = self.layer_norm(x)
        
        # Feed-forward
        h = self.act(self.c_fc(x_norm))
        h = self.c_proj(h)
        h = self.dropout(h)
        
        # Residual connection
        return x + h


class VedicBlock(nn.Module):
    """Transformer block with attention and MLP layers."""
    
    def __init__(self, config: VedicGPTConfig):
        super().__init__()
        self.config = config
        
        # Attention layer
        self.attn = VedicAttention(config)
        
        # MLP layer
        self.mlp = VedicMLP(config)
        
    def forward(
        self,
        x: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Forward pass through transformer block.
        
        Args:
            x: Input embeddings
            attention_mask: Attention mask
            
        Returns:
            Block output
        """
        # Self-attention
        x = self.attn(x, attention_mask)
        
        # Feed-forward
        x = self.mlp(x)
        
        return x


class VedicGPT(PreTrainedModel):
    """Vedic GPT model for generating responses based on Vedic knowledge."""
    
    config_class = VedicGPTConfig
    
    def __init__(self, config: VedicGPTConfig):
        super().__init__(config)
        self.config = config
        
        # Embedding layer
        self.embeddings = VedicEmbedding(config)
        
        # Transformer blocks
        self.blocks = nn.ModuleList([
            VedicBlock(config) for _ in range(config.n_layer)
        ])
        
        # Final layer norm
        self.layer_norm = nn.LayerNorm(config.n_embd, eps=config.layer_norm_epsilon)
        
        # Language modeling head
        self.lm_head = nn.Linear(config.n_embd, config.vocab_size, bias=False)
        
        # Initialize weights
        self.init_weights()
        
        logger.info(f"Initialized VedicGPT with {config.n_layer} layers, {config.n_embd} hidden size")
    
    def init_weights(self):
        """Initialize model weights."""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                module.weight.data.normal_(mean=0.0, std=self.config.initializer_range)
                if module.bias is not None:
                    module.bias.data.zero_()
            elif isinstance(module, nn.Embedding):
                module.weight.data.normal_(mean=0.0, std=self.config.initializer_range)
            elif isinstance(module, nn.LayerNorm):
                module.bias.data.zero_()
                module.weight.data.fill_(1.0)
    
    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None,
        language_ids: Optional[torch.Tensor] = None,
        context_ids: Optional[torch.Tensor] = None,
        labels: Optional[torch.Tensor] = None,
        past_key_values: Optional[Tuple[Tuple[torch.Tensor]]] = None,
        use_cache: Optional[bool] = None,
        output_attentions: Optional[bool] = None,
        output_hidden_states: Optional[bool] = None,
        return_dict: Optional[bool] = None,
    ) -> CausalLMOutputWithPast:
        """
        Forward pass through the model.
        
        Args:
            input_ids: Input token IDs
            attention_mask: Attention mask
            language_ids: Language IDs
            context_ids: Context IDs
            labels: Labels for language modeling
            past_key_values: Past key values for generation
            use_cache: Whether to use cache
            output_attentions: Whether to output attentions
            output_hidden_states: Whether to output hidden states
            return_dict: Whether to return dict
            
        Returns:
            Model output
        """
        return_dict = return_dict if return_dict is not None else self.config.use_return_dict
        
        # Get embeddings
        hidden_states = self.embeddings(input_ids, language_ids, context_ids)
        
        # Pass through transformer blocks
        for block in self.blocks:
            hidden_states = block(hidden_states, attention_mask)
        
        # Final layer norm
        hidden_states = self.layer_norm(hidden_states)
        
        # Language modeling head
        logits = self.lm_head(hidden_states)
        
        # Compute loss if labels provided
        loss = None
        if labels is not None:
            # Shift so that tokens < n predict n
            shift_logits = logits[..., :-1, :].contiguous()
            shift_labels = labels[..., 1:].contiguous()
            
            # Flatten the tokens
            loss_fct = nn.CrossEntropyLoss()
            loss = loss_fct(shift_logits.view(-1, shift_logits.size(-1)), shift_labels.view(-1))
        
        if not return_dict:
            output = (logits,)
            if output_hidden_states:
                output = output + (hidden_states,)
            return ((loss,) + output) if loss is not None else output
        
        return CausalLMOutputWithPast(
            loss=loss,
            logits=logits,
            past_key_values=past_key_values,
            hidden_states=hidden_states if output_hidden_states else None,
            attentions=None,
        )
    
    def generate(
        self,
        input_ids: torch.Tensor,
        max_length: int = 100,
        temperature: float = 1.0,
        top_p: float = 0.9,
        do_sample: bool = True,
        pad_token_id: Optional[int] = None,
        eos_token_id: Optional[int] = None,
        **kwargs
    ) -> torch.Tensor:
        """
        Generate text using the model.
        
        Args:
            input_ids: Input token IDs
            max_length: Maximum generation length
            temperature: Sampling temperature
            top_p: Top-p sampling parameter
            do_sample: Whether to use sampling
            pad_token_id: Padding token ID
            eos_token_id: End-of-sequence token ID
            
        Returns:
            Generated token IDs
        """
        self.eval()
        
        with torch.no_grad():
            for _ in range(max_length - input_ids.size(1)):
                # Forward pass
                outputs = self.forward(input_ids)
                logits = outputs.logits[:, -1, :]
                
                # Apply temperature
                if temperature != 1.0:
                    logits = logits / temperature
                
                # Apply top-p sampling
                if do_sample:
                    if top_p < 1.0:
                        sorted_logits, sorted_indices = torch.sort(logits, descending=True)
                        cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
                        
                        # Remove tokens with cumulative probability above the threshold
                        sorted_indices_to_remove = cumulative_probs > top_p
                        sorted_indices_to_remove[..., 1:] = sorted_indices_to_remove[..., :-1].clone()
                        sorted_indices_to_remove[..., 0] = 0
                        
                        indices_to_remove = sorted_indices_to_remove.scatter(1, sorted_indices, sorted_indices_to_remove)
                        logits[indices_to_remove] = float('-inf')
                    
                    # Sample from the distribution
                    probs = F.softmax(logits, dim=-1)
                    next_token = torch.multinomial(probs, num_samples=1)
                else:
                    # Greedy decoding
                    next_token = torch.argmax(logits, dim=-1, keepdim=True)
                
                # Append to input_ids
                input_ids = torch.cat([input_ids, next_token], dim=1)
                
                # Check for end-of-sequence
                if eos_token_id is not None and next_token.item() == eos_token_id:
                    break
        
        return input_ids
