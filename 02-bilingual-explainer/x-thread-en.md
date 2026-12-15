# X Thread — English Draft

> **Draft sample work by Sarahhh Builds. Not posted. Not client work or financial advice.**

## 1/9
A Solana wallet can look richer or more trustworthy than it really is.

Copied token names, dust transfers, and friendly explorer labels can mislead you.

Here’s how I read onchain activity without getting fooled 🧵

## 2/9
Start with basics: correct full address, correct cluster.

Viewing public history needs only a public address or transaction signature—never a seed phrase or private key.

## 3/9
Compare the whole address, not just the first and last characters.

Address poisoning puts a look-alike in your history and waits for you to copy the wrong recipient.

## 4/9
Tokens don’t sit “inside” your wallet address.

Each token balance lives in a separate token account tied to one mint and one owner. Your wallet mainly shows its SOL.

## 5/9
A token’s identity is its mint address—not its name, ticker, or logo.

Another mint can copy the presentation. Get the mint from an official source and compare every character.

## 6/9
Read transactions in layers:

Status → signers → instructions → balance changes → logs.

An explorer label is an interpretation. Balance changes show what actually moved.

## 7/9
A small SOL decrease isn’t always a purchase or loss.

It may be the base fee, an optional prioritization fee, or a refundable balance for a new token account.

## 8/9
When an explorer view looks strange, cross-check it.

Another explorer or Solana RPC methods such as getTransaction can reveal the underlying record without the friendly label.

## 9/9
My rule: account model first, balance changes second, labels last.

I’m building Sarahhh Builds in public from zero. More research, content, design, and small tools here:
https://github.com/SarahhhBuilds
