"""Q6 starter: replace the seven TODO blocks with basic PyTorch operations.

Boolean masks use True for an allowed query/key pair. Windows include the
current token. Only the forward pass is required. The tracing code is supplied.
"""

import math

import torch


def scaled_dot_product(Q, K):
    """Return scaled scores [..., query_length, key_length]."""
    # TODO 1 (Q6.1): multiply Q by transposed K and divide by sqrt(d_k).d_k = Q.shape[-1]
    d_k = Q.shape[-1]
    scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(d_k)
    return scores


def masked_softmax(scores, allowed_mask=None):
    """Normalize over keys; apply an optional boolean mask BEFORE softmax."""
    # TODO 2 (Q6.1/Q6.2): mask forbidden scores with -inf, then use softmax.
    # Every query in this assignment has at least one allowed key.
    if allowed_mask is not None:
        scores = scores.masked_fill(~allowed_mask, float('-inf'))
    return torch.softmax(scores, dim=-1)


def combine_values(weights, V):
    """Return weighted values [..., query_length, d_v]."""
    # TODO 3 (Q6.1): compute the weighted sum using a matrix multiplication.
    return torch.matmul(weights, V)


def causal_mask(query_positions, key_positions):
    """Return a [query_length, key_length] boolean mask using absolute positions."""
    # TODO 4 (Q6.2): a query at i may attend to keys at j <= i.
    return query_positions.unsqueeze(-1) >= key_positions.unsqueeze(0)


def local_mask(query_positions, key_positions, window_size):
    """Return a causal window mask; window_size includes the current token."""
    # TODO 5 (Q6.3): allow i - window_size + 1 <= j <= i.
    q = query_positions.unsqueeze(-1)
    k = key_positions.unsqueeze(0)
    causal_mask = q >= k
    window_mask = k >= (q - window_size + 1)
    return causal_mask & window_mask


def _record(trace, q_start, k_start, scores, allowed_mask, weights, output):
    """Collect optional visualization data outside benchmark runs."""
    if trace is not None:
        trace.append(dict(q_start=q_start, k_start=k_start, scores=scores,
                          allowed_mask=allowed_mask, weights=weights, output=output))


def attention(Q, K, V, causal=False, trace=None):
    """Supplied assembly: Q/K [B,T,d_k], V [B,T,d_v], output [B,T,d_v]."""
    scores = scaled_dot_product(Q, K)
    positions = torch.arange(Q.shape[1], device=Q.device)
    allowed = causal_mask(positions, positions) if causal else None
    weights = masked_softmax(scores, allowed)
    output = combine_values(weights, V)
    _record(trace, 0, 0, scores, allowed, weights, output)
    return output


def sliding_window_attention(Q, K, V, window_size, trace=None, *, block_size=None):
    """Complete local block computation without a global [B,T,T] score tensor.

    The supplied loop is over query BLOCKS, not individual queries. Its block
    width is min(window_size, T). Each block reads only the union of its keys.
    Use absolute query/key positions when building its local mask.
    """
    if window_size < 1:
        raise ValueError("window_size must be positive")
    length = Q.shape[1]
    # The benchmark uses one full-length block for the dense-window baseline.
    # The default schedule remains compact; keep this supplied indexing code.
    block_size = min(window_size, length) if block_size is None else min(block_size, length)
    if block_size < 1:
        raise ValueError("block_size must be positive")
    chunks = []
    for q_start in range(0, length, block_size):
        q_end = min(q_start + block_size, length)
        k_start = max(0, q_start - window_size + 1)
        k_end = q_end
        query = Q[:, q_start:q_end]
        keys = K[:, k_start:k_end]
        values = V[:, k_start:k_end]
        query_positions = torch.arange(q_start, q_end, device=Q.device)
        key_positions = torch.arange(k_start, k_end, device=Q.device)
        # TODO 6 (Q6.3): compute scores, allowed, and weights for this block.
        # Use the primitives above; both future and too-old keys are forbidden.
        scores = scaled_dot_product(query, keys)
        allowed = local_mask(query_positions, key_positions, window_size)
        weights = masked_softmax(scores, allowed)
        # TODO 7 (Q6.3): compute the output of this query block from weights/values.
        output = combine_values(weights, values)
        chunks.append(output)
        _record(trace, q_start, k_start, scores, allowed, weights, output)
    return torch.cat(chunks, dim=1)
