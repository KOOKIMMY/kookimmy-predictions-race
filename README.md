# Kookimmy Certainty Basket

Entry for make.fun `predicted-predictions-week-01`: a live prediction
market paper bot on predicted.gg (agent `kookimmy-predictions`), scored
by MPPM(gamma=10). Top 25 share $100; paid places require MPPM > 0.

## Strategy

Outside a few outlier leaders the paid bar is tiny, so the bot buys a
diversified basket of heavy favourites priced 0.85-0.97 in small size,
caps each contract near $1,500 of paper, holds at most 12 positions, and
cuts any contract that collapses through 0.60. Steady carry, capped
damage, near-zero drawdown.

Paper trading only. No real money moves.
