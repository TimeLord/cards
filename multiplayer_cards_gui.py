import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, Canvas
import random
from enum import Enum

class Suit(Enum):
    HEARTS = "♥"
    DIAMONDS = "♦"
    CLUBS = "♣"
    SPADES = "♠"

class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit
        self.face_up = False
    
    def __str__(self):
        return f"{self.rank}{self.suit.value}"
    
    def blackjack_value(self):
        if self.rank in ['J', 'Q', 'K']:
            return 10
        elif self.rank == 'A':
            return 11
        return int(self.rank)
    
    def poker_value(self):
        if self.rank == 'A':
            return 14
        elif self.rank == 'K':
            return 13
        elif self.rank == 'Q':
            return 12
        elif self.rank == 'J':
            return 11
        return int(self.rank)

class Deck:
    def __init__(self):
        self.cards = []
        self.reset()
    
    def reset(self):
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        self.cards = [Card(rank, suit) for suit in Suit for rank in ranks]
        random.shuffle(self.cards)
    
    def deal(self):
        return self.cards.pop()

class Player:
    def __init__(self, name, is_human=False, skill_level=1):
        self.name = name
        self.hand = []
        self.chips = 100
        self.is_human = is_human
        self.skill_level = skill_level
        self.total_wagered = 0
        self.total_winnings = 0
        self.current_bet = 0
        self.folded = False
        self.folded_hand = []
        self.discarded_cards = []
    
    def add_card(self, card):
        self.hand.append(card)
    
    def clear_hand(self):
        self.hand = []
        self.folded_hand = []
        self.folded = False
        self.discarded_cards = []
    
    def blackjack_total(self):
        total = sum(card.blackjack_value() for card in self.hand)
        aces = sum(1 for card in self.hand if card.rank == 'A')
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        return total
    
    def show_hand(self):
        sorted_hand = sorted(self.hand, key=lambda card: (card.poker_value(), card.suit.value))
        return " ".join(str(card) for card in sorted_hand)
    
    def evaluate_poker_hand(self):
        values = sorted([card.poker_value() for card in self.hand], reverse=True)
        suits = [card.suit for card in self.hand]
        
        is_flush = len(set(suits)) == 1
        is_straight = all(values[i] - values[i+1] == 1 for i in range(4))
        
        if values == [14, 5, 4, 3, 2]:
            is_straight = True
            values = [5, 4, 3, 2, 1]
        
        value_counts = {}
        for v in values:
            value_counts[v] = value_counts.get(v, 0) + 1
        
        counts = sorted(value_counts.values(), reverse=True)
        unique_values = sorted(value_counts.keys(), key=lambda x: (value_counts[x], x), reverse=True)
        
        if is_straight and is_flush:
            if values[0] == 14:
                return (9, values)
            return (8, values)
        elif counts == [4, 1]:
            return (7, unique_values)
        elif counts == [3, 2]:
            return (6, unique_values)
        elif is_flush:
            return (5, values)
        elif is_straight:
            return (4, values)
        elif counts == [3, 1, 1]:
            return (3, unique_values)
        elif counts == [2, 2, 1]:
            return (2, unique_values)
        elif counts == [2, 1, 1, 1]:
            return (1, unique_values)
        else:
            return (0, values)
    
    def get_hand_name(self):
        rank, _ = self.evaluate_poker_hand()
        names = ["High Card", "One Pair", "Two Pair", "Three of a Kind", "Straight", 
                "Flush", "Full House", "Four of a Kind", "Straight Flush", "Royal Flush"]
        return names[rank]

class CardGameGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Multiplayer Cards")
        self.root.geometry("1400x900")
        
        self.deck = Deck()
        self.players = []
        self.eliminated_players = []
        self.bet_amount = 5
        self.pot = 0
        self.game_type = None
        self.current_player_index = 0
        self.current_bet = 0
        self.selected_cards = set()
        self.card_buttons = []
        self.human_has_discarded = False
        self.betting_round_complete = False
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Multiplayer Cards", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # Game info frame
        self.info_frame = ttk.LabelFrame(main_frame, text="Game Info", padding="5")
        self.info_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        self.pot_label = ttk.Label(self.info_frame, text="Pot: $0")
        self.pot_label.grid(row=0, column=0, padx=10)
        
        self.game_status = ttk.Label(self.info_frame, text="Welcome! Set up your game below.")
        self.game_status.grid(row=0, column=1, padx=10)
        
        # AI Players display frame
        self.ai_frame = ttk.LabelFrame(main_frame, text="AI Players", padding="5")
        self.ai_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Your hand frame
        self.hand_frame = ttk.LabelFrame(main_frame, text="Your Hand", padding="5")
        self.hand_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        self.hand_value_label = ttk.Label(self.hand_frame, text="")
        self.hand_value_label.grid(row=0, column=0, padx=10)
        
        # Cards display frame
        self.cards_frame = ttk.Frame(self.hand_frame)
        self.cards_frame.grid(row=1, column=0, columnspan=3, pady=5)
        
        # Action buttons frame
        self.action_frame = ttk.LabelFrame(main_frame, text="Actions", padding="5")
        self.action_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Game setup frame
        self.setup_frame = ttk.LabelFrame(main_frame, text="Game Setup", padding="5")
        self.setup_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Agent count selection
        ttk.Label(self.setup_frame, text="AI Agents:").grid(row=0, column=0, padx=5)
        self.agent_var = tk.IntVar(value=4)
        agent_frame = ttk.Frame(self.setup_frame)
        agent_frame.grid(row=0, column=1, padx=5)
        for i in range(1, 5):
            ttk.Radiobutton(agent_frame, text=str(i), variable=self.agent_var, value=i).pack(side=tk.LEFT, padx=2)
        
        # Game type selection
        ttk.Label(self.setup_frame, text="Game Type:").grid(row=0, column=2, padx=5)
        self.game_var = tk.StringVar(value="poker")
        game_frame = ttk.Frame(self.setup_frame)
        game_frame.grid(row=0, column=3, padx=5)
        ttk.Radiobutton(game_frame, text="Blackjack", variable=self.game_var, value="blackjack").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(game_frame, text="Poker", variable=self.game_var, value="poker").pack(side=tk.LEFT, padx=5)
        # ttk.Radiobutton(game_frame, text="Poker", variable=self.game_var, value="poker").pack(side=tk.LEFT, padx=5)
        
        # Start button
        ttk.Button(self.setup_frame, text="Start Game", command=self.start_new_game).grid(row=0, column=4, padx=10)
        ttk.Button(self.setup_frame, text="Quit", command=self.root.quit).grid(row=0, column=5, padx=10)
        
        # Control buttons
        # control_frame = ttk.Frame(main_frame)
        # control_frame.grid(row=6, column=0, columnspan=3, pady=10)
        
        #ttk.Button(game_frame, text="Quit", command=self.root.quit).grid(row=0, column=5, padx=10)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
    def start_new_game(self):
        self.game_type = self.game_var.get()
        num_agents = self.agent_var.get()
        
        # Setup players
        agent_names = ["Mel", "Bob", "Tom", "Amy"]
        self.players = [Player("You", True)]
        for i in range(num_agents):
            self.players.append(Player(agent_names[i], skill_level=i+1))
        
        self.update_player_display()
        self.game_status.config(text=f"Starting {self.game_type.title()} game...")
        self.root.after(0, self.start_round)
        
    def draw_card(self, canvas, card, x, y, width=60, height=80, face_down=False):
        if face_down:
            # Draw face-down card with pattern and border
            canvas.create_rectangle(x, y, x+width, y+height, fill="blue", outline="black", width=5)
            canvas.create_text(x+width//2, y+height//2, text="***", font=("Arial", 12, "bold"), fill="white")
        else:
            # Card background with border
            color = "red" if card.suit in [Suit.HEARTS, Suit.DIAMONDS] else "black"
            canvas.create_rectangle(x, y, x+width, y+height, fill="white", outline="black", width=5)
            
            # Card text - use same font size as human player
            canvas.create_text(x+width//2, y+height//2, text=str(card), font=("Arial", 18, "bold"), fill=color)
        
    def update_player_display(self):
        # Clear existing widgets
        for widget in self.ai_frame.winfo_children():
            widget.destroy()
        
        # Display AI players' cards
        for i, player in enumerate(self.players[1:], 1):
            if not player.hand:
                continue
                
            player_frame = ttk.LabelFrame(self.ai_frame, text=player.name, padding="5")
            player_frame.grid(row=0, column=i-1, padx=10, pady=5)
            
            canvas = Canvas(player_frame, width=285, height=140, bg="green")
            canvas.grid(row=0, column=0)
            
            # Show cards based on face_up status
            for j, card in enumerate(player.hand):
                self.draw_card(canvas, card, j*50+10, 15, width=40, height=55, face_down=not card.face_up)
            
            # Show chips in lower right corner
            chip_text = f"${player.chips}"
            if player.current_bet > 0:
                chip_text += f" (bet: ${player.current_bet})"
            canvas.create_text(270, 125, text=chip_text, font=("Arial", 18, "bold"), fill="yellow", anchor="se")
    
    def card_clicked(self, card_index):
        if self.game_type != 'poker':
            return
            
        if card_index in self.selected_cards:
            self.selected_cards.remove(card_index)
        else:
            self.selected_cards.add(card_index)
        self.update_hand_display()
    
    def update_hand_display(self):
        human_player = self.players[0]
        
        # Clear existing card buttons
        for widget in self.cards_frame.winfo_children():
            widget.destroy()
        self.card_buttons = []
        
        # Display hand value
        if self.game_type == 'blackjack':
            total = human_player.blackjack_total()
            status = "BUST!" if total > 21 else f"Total: {total}"
            self.hand_value_label.config(text=status)
        else:
            self.hand_value_label.config(text=f"Hand: {human_player.get_hand_name()}")
        
        # Create clickable card buttons - show all cards for human player
        col = 0
        for i, card in enumerate(human_player.hand):
            color = "red" if card.suit in [Suit.HEARTS, Suit.DIAMONDS] else "black"
            bg_color = "lightblue" if i in self.selected_cards else "white"
            
            card_btn = tk.Button(self.cards_frame, text=str(card), width=8, height=4,
                               bg=bg_color, fg=color, font=("Arial", 18, "bold"),
                               command=lambda idx=i: self.card_clicked(idx))
            card_btn.grid(row=0, column=col, padx=2)
            self.card_buttons.append(card_btn)
            col += 1
        
        # Show discarded cards on same row
        if human_player.discarded_cards:
            # Add separator
            separator = ttk.Label(self.cards_frame, text="|", font=("Arial", 16))
            separator.grid(row=0, column=col, padx=10)
            col += 1
            
            for i, card in enumerate(human_player.discarded_cards):
                color = "red" if card.suit in [Suit.HEARTS, Suit.DIAMONDS] else "black"
                discard_btn = tk.Button(self.cards_frame, text=str(card), width=8, height=4,
                                      bg="lightgray", fg=color, font=("Arial", 18, "bold"),
                                      state="disabled")
                discard_btn.grid(row=0, column=col, padx=1)
                col += 1
        
        # Show human player chips to the right
        chip_text = f"Chips: ${human_player.chips}"
        if human_player.current_bet > 0:
            chip_text += f" | Bet: ${human_player.current_bet}"
        chip_label = ttk.Label(self.cards_frame, text=chip_text, font=("Arial", 12, "bold"))
        chip_label.grid(row=0, column=col+1, padx=20)
    
    def start_round(self):
        self.deck.reset()
        self.pot = 0
        self.current_bet = 0
        self.human_has_discarded = False
        self.betting_round_complete = False
        
        # Reset player states
        for player in self.players:
            player.clear_hand()
            player.current_bet = 0
            player.folded = False
        
        if self.game_type == 'blackjack':
            self.play_blackjack_round()
        else:
            self.play_poker_round()
    
    def play_blackjack_round(self):
        # Place bets
        for player in self.players:
            player.chips -= self.bet_amount
            player.total_wagered += self.bet_amount
        
        # Deal initial cards
        for _ in range(2):
            for player in self.players:
                player.add_card(self.deck.deal())
        
        self.update_hand_display()
        self.update_player_display()
        self.pot_label.config(text=f"Pot: ${self.bet_amount * len(self.players)}")
        
        # Setup action buttons for human player
        self.setup_blackjack_actions()
    
    def setup_blackjack_actions(self):
        # Clear existing action buttons
        for widget in self.action_frame.winfo_children():
            widget.destroy()
        
        human_player = self.players[0]
        if human_player.blackjack_total() >= 21:
            self.finish_blackjack_round()
            return
            
        ttk.Button(self.action_frame, text="Hit", command=self.blackjack_hit).grid(row=0, column=0, padx=5)
        ttk.Button(self.action_frame, text="Stand", command=self.blackjack_stand).grid(row=0, column=1, padx=5)
    
    def blackjack_hit(self):
        human_player = self.players[0]
        human_player.add_card(self.deck.deal())
        self.update_hand_display()
        
        if human_player.blackjack_total() >= 21:
            self.finish_blackjack_round()
        else:
            self.setup_blackjack_actions()
    
    def blackjack_stand(self):
        self.finish_blackjack_round()
    
    def finish_blackjack_round(self):
        # Clear action buttons
        for widget in self.action_frame.winfo_children():
            widget.destroy()
        
        # AI players play
        for player in self.players[1:]:
            while player.blackjack_total() < 17:
                player.add_card(self.deck.deal())
        
        # Determine winner
        pot = self.bet_amount * len(self.players)
        valid_players = [(p, p.blackjack_total()) for p in self.players if p.blackjack_total() <= 21]
        
        if valid_players:
            max_score = max(valid_players, key=lambda x: x[1])[1]
            winners = [p for p, score in valid_players if score == max_score]
            split_pot = pot // len(winners)
            
            for winner in winners:
                winner.chips += split_pot
                winner.total_winnings += split_pot
            
            if len(winners) == 1:
                result_text = f"Winner: {winners[0].name} with {max_score}! Wins ${pot}"
            else:
                winner_names = ', '.join(w.name for w in winners)
                result_text = f"Tie! {winner_names} with {max_score}! Each wins ${split_pot}"
        else:
            result_text = "Everyone busted!"
        
        # Show results
        results = []
        for player in self.players:
            total = player.blackjack_total()
            status = "BUST" if total > 21 else str(total)
            results.append(f"{player.name}: {player.show_hand()} ({status})")
        
        messagebox.showinfo("Round Results", result_text + "\n\n" + "\n".join(results))
        
        self.update_player_display()
        self.check_game_over()
    
    def play_poker_round(self):
        # Ante up
        for player in self.players:
            ante = min(self.bet_amount // 2, player.chips)
            player.chips -= ante
            player.total_wagered += ante
            self.pot += ante
        
        # Deal 5 cards - first 2 face-up, last 3 face-down
        for _ in range(5):
            for player in self.players:
                card = self.deck.deal()
                if len(player.hand) < 2:  # First 2 cards face-up
                    card.face_up = True
                player.add_card(card)
        
        self.update_hand_display()
        self.update_player_display()
        self.pot_label.config(text=f"Pot: ${self.pot}")
        
        # Start betting round
        self.current_player_index = 0
        self.poker_betting_round()
    
    def poker_betting_round(self):
        # Clear action buttons
        for widget in self.action_frame.winfo_children():
            widget.destroy()
        
        # Human player actions
        if self.current_player_index == 0 and not self.players[0].folded:
            self.setup_poker_actions()
        else:
            # AI player actions
            self.ai_poker_action()
    
    def custom_bet(self):
        amount = simpledialog.askinteger("Custom Bet", "Enter bet amount (1-10):", minvalue=1, maxvalue=10)
        if amount:
            self.poker_bet(amount)
    
    def discard_selected_cards(self):
        if not self.selected_cards or self.game_type != 'poker':
            return
            
        human_player = self.players[0]
        # Remove selected cards and track face-up status
        cards_to_remove = []
        face_up_positions = []
        
        for i in sorted(self.selected_cards, reverse=True):
            card = human_player.hand[i]
            if card.face_up:
                face_up_positions.append(len(human_player.discarded_cards))
            cards_to_remove.append(card)
            human_player.discarded_cards.append(human_player.hand.pop(i))
        
        # Draw new cards - face-up cards replace face-up positions
        for i, pos in enumerate(face_up_positions):
            new_card = self.deck.deal()
            new_card.face_up = True
            human_player.add_card(new_card)
        
        # Draw remaining cards face-down
        remaining_cards = len(cards_to_remove) - len(face_up_positions)
        for _ in range(remaining_cards):
            new_card = self.deck.deal()
            new_card.face_up = False
            human_player.add_card(new_card)
        
        self.selected_cards.clear()
        self.human_has_discarded = True
        self.update_hand_display()
        self.setup_poker_actions()
    
    def setup_poker_actions(self):
        player = self.players[0]
        
        # Clear existing action buttons
        for widget in self.action_frame.winfo_children():
            widget.destroy()
        
        # Check if player needs to call a raise
        if self.current_bet > player.current_bet:
            call_amount = self.current_bet - player.current_bet
            ttk.Button(self.action_frame, text=f"Call ${call_amount}", 
                      command=lambda: self.poker_call(call_amount)).grid(row=0, column=0, padx=5)
            ttk.Button(self.action_frame, text="Raise", command=self.poker_raise).grid(row=0, column=1, padx=5)
            ttk.Button(self.action_frame, text="Fold", command=self.poker_fold).grid(row=0, column=2, padx=5)
        else:
            ttk.Button(self.action_frame, text="Check", command=self.poker_check).grid(row=0, column=0, padx=5)
            ttk.Button(self.action_frame, text="Bet", command=self.poker_bet_5).grid(row=0, column=1, padx=5)
            ttk.Button(self.action_frame, text="Custom Bet", command=self.custom_bet).grid(row=0, column=2, padx=5)
            ttk.Button(self.action_frame, text="Fold", command=self.poker_fold).grid(row=0, column=3, padx=5)
            
            # Only show discard button if player hasn't discarded yet this round
            if not self.human_has_discarded:
                ttk.Button(self.action_frame, text="Discard Selected", 
                          command=self.discard_selected_cards).grid(row=1, column=0, padx=5)
    
    def poker_bet_5(self):
        self.poker_bet(5)
    
    def poker_raise(self):
        amount = simpledialog.askinteger("Raise", "Enter raise amount (1-10):", minvalue=1, maxvalue=10)
        if amount:
            player = self.players[0]
            call_amount = self.current_bet - player.current_bet
            total_amount = call_amount + amount
            if player.chips >= total_amount:
                player.chips -= total_amount
                player.current_bet += total_amount
                self.pot += total_amount
                self.current_bet = player.current_bet
                self.game_status.config(text=f"You raise ${amount} (total bet ${player.current_bet})")
                self.update_player_display()
                self.pot_label.config(text=f"Pot: ${self.pot}")
            self.next_poker_player()
    
    def poker_check(self):
        self.game_status.config(text="You check")
        self.next_poker_player()
    
    def poker_bet(self, amount):
        player = self.players[0]
        if player.chips >= amount:
            player.chips -= amount
            player.current_bet += amount
            self.pot += amount
            self.current_bet = max(self.current_bet, player.current_bet)
            self.game_status.config(text=f"You bet ${amount}")
            self.update_player_display()
            self.pot_label.config(text=f"Pot: ${self.pot}")
        self.next_poker_player()
    
    def poker_call(self, amount):
        player = self.players[0]
        if player.chips >= amount:
            player.chips -= amount
            player.current_bet += amount
            self.pot += amount
            self.game_status.config(text=f"You call ${amount}")
            self.update_player_display()
            self.pot_label.config(text=f"Pot: ${self.pot}")
        self.next_poker_player()
    
    def poker_fold(self):
        self.players[0].folded = True
        self.players[0].folded_hand = self.players[0].hand.copy()  # Save complete hand
        self.game_status.config(text="You fold")
        self.update_player_display()
        self.next_poker_player()
    
    def calculate_bluff_factor(self, player):
        # Analyze visible face-up cards from all opponents
        visible_cards = []
        for p in self.players:
            if p != player and not p.folded:
                visible_cards.extend([c for c in p.hand if c.face_up])
        
        # Count high cards visible to opponents
        high_cards_visible = sum(1 for c in visible_cards if c.rank in ['J', 'Q', 'K', 'A'])
        total_visible = len(visible_cards)
        
        # Base bluff probability (20%)
        bluff_chance = 0.2
        
        # Adjust based on pot odds and visible cards
        if total_visible > 0:
            high_card_ratio = high_cards_visible / total_visible
            if high_card_ratio < 0.3:  # Few high cards visible, more likely to bluff
                bluff_chance += 0.15
            elif high_card_ratio > 0.6:  # Many high cards visible, less likely to bluff
                bluff_chance -= 0.1
        
        return min(0.4, max(0.1, bluff_chance))  # Keep between 10-40%
    
    def calculate_bet_amount(self, player, base_amount):
        # Vary bet amounts to hide hand strength
        pot_ratio = self.pot / max(50, player.chips)  # Pot size relative to stack
        
        # Random variation (±30%)
        variation = random.uniform(0.7, 1.3)
        
        # Adjust for pot size
        if pot_ratio > 0.3:  # Large pot, bet more aggressively
            variation *= 1.2
        elif pot_ratio < 0.1:  # Small pot, bet more conservatively
            variation *= 0.8
        
        # Calculate final amount
        varied_amount = int(base_amount * variation)
        return max(1, min(varied_amount, player.chips))
    
    def ai_poker_action(self):
        player = self.players[self.current_player_index]
        if player.folded:
            self.next_poker_player()
            return
        
        # AI discard logic if they have 5 cards and haven't discarded yet
        if len(player.hand) == 5 and not player.discarded_cards:
            hand_rank = player.evaluate_poker_hand()[0]
            
            if hand_rank == 0:  # High card - keep 2 highest
                values = [(card.poker_value(), card) for card in player.hand]
                values.sort(reverse=True)
                discarded = [card for _, card in values[2:]]
                kept_cards = [card for _, card in values[:2]]
                
                # Replace discarded cards, maintaining face-up status
                for card in discarded:
                    player.discarded_cards.append(card)
                    player.hand.remove(card)
                    new_card = self.deck.deal()
                    new_card.face_up = card.face_up
                    player.add_card(new_card)
                    
            elif hand_rank == 1:  # One pair - keep pair
                values = [card.poker_value() for card in player.hand]
                pair_value = max(set(values), key=values.count)
                discarded = [card for card in player.hand if card.poker_value() != pair_value]
                
                for card in discarded:
                    player.discarded_cards.append(card)
                    player.hand.remove(card)
                    new_card = self.deck.deal()
                    new_card.face_up = card.face_up
                    player.add_card(new_card)
                    
            elif hand_rank == 2:  # Two pair - keep pairs
                values = [card.poker_value() for card in player.hand]
                pair_values = [v for v in set(values) if values.count(v) == 2]
                discarded = [card for card in player.hand if card.poker_value() not in pair_values]
                
                for card in discarded:
                    player.discarded_cards.append(card)
                    player.hand.remove(card)
                    new_card = self.deck.deal()
                    new_card.face_up = card.face_up
                    player.add_card(new_card)
        
        # Evaluate hand strength and bluffing factors
        hand_rank = player.evaluate_poker_hand()[0]
        bluff_chance = self.calculate_bluff_factor(player)
        is_bluffing = random.random() < bluff_chance
        
        if hand_rank >= 3 or (hand_rank >= 1 and is_bluffing):  # Strong hand or bluffing
            if self.current_bet == 0:
                base_bet = 5 if hand_rank >= 3 else 3  # Smaller bluff bets
                bet_amount = self.calculate_bet_amount(player, base_bet)
                player.chips -= bet_amount
                player.current_bet += bet_amount
                self.pot += bet_amount
                self.current_bet = max(self.current_bet, player.current_bet)
                action_text = f"{player.name} bets ${bet_amount}"
            elif player.current_bet < self.current_bet:
                call_amount = self.current_bet - player.current_bet
                if call_amount <= player.chips:
                    # Decide whether to call or raise based on hand strength and bluffing
                    raise_prob = 0.6 if hand_rank >= 3 else 0.25 if is_bluffing else 0.1
                    if random.random() < raise_prob:
                        base_raise = 5 if hand_rank >= 3 else 3
                        raise_amount = min(self.calculate_bet_amount(player, base_raise), player.chips - call_amount)
                        if raise_amount > 0:
                            total_amount = call_amount + raise_amount
                            player.chips -= total_amount
                            player.current_bet += total_amount
                            self.pot += total_amount
                            self.current_bet = player.current_bet
                            action_text = f"{player.name} raises ${raise_amount}"
                        else:
                            player.chips -= call_amount
                            player.current_bet += call_amount
                            self.pot += call_amount
                            action_text = f"{player.name} calls ${call_amount}"
                    else:
                        player.chips -= call_amount
                        player.current_bet += call_amount
                        self.pot += call_amount
                        action_text = f"{player.name} calls ${call_amount}"
                else:
                    player.folded = True
                    player.folded_hand = player.hand.copy()
                    action_text = f"{player.name} folds"
            else:
                action_text = f"{player.name} checks"
        elif hand_rank >= 1:  # Decent hand, no bluff
            if self.current_bet == 0:
                action_text = f"{player.name} checks"
            elif player.current_bet < self.current_bet:
                call_amount = self.current_bet - player.current_bet
                if call_amount <= player.chips and call_amount <= self.calculate_bet_amount(player, 5):
                    player.chips -= call_amount
                    player.current_bet += call_amount
                    self.pot += call_amount
                    action_text = f"{player.name} calls ${call_amount}"
                else:
                    player.folded = True
                    player.folded_hand = player.hand.copy()
                    action_text = f"{player.name} folds"
            else:
                action_text = f"{player.name} checks"
        else:  # Weak hand
            if self.current_bet > player.current_bet:
                # Sometimes bluff with weak hands if pot is small
                if is_bluffing and self.current_bet <= 3 and self.pot < 20:
                    call_amount = self.current_bet - player.current_bet
                    if call_amount <= player.chips:
                        player.chips -= call_amount
                        player.current_bet += call_amount
                        self.pot += call_amount
                        action_text = f"{player.name} calls ${call_amount}"
                    else:
                        player.folded = True
                        player.folded_hand = player.hand.copy()
                        action_text = f"{player.name} folds"
                else:
                    player.folded = True
                    player.folded_hand = player.hand.copy()
                    action_text = f"{player.name} folds"
            else:
                action_text = f"{player.name} checks"
        
        self.game_status.config(text=action_text)
        self.update_player_display()
        self.pot_label.config(text=f"Pot: ${self.pot}")
        
        self.next_poker_player()
    
    def next_poker_player(self):
        # Continue to next player
        self.current_player_index += 1
        if self.current_player_index >= len(self.players):
            # Check if betting round is complete after all players have acted
            active_players = [p for p in self.players if not p.folded]
            
            # If only one player left, end round
            if len(active_players) <= 1:
                self.finish_poker_round()
                return
            
            # Check if all active players have matched the current bet
            all_matched = all(p.current_bet == self.current_bet for p in active_players)
            
            if all_matched:
                # All players have acted and matched bets - round complete
                self.finish_poker_round()
            else:
                # Wrap around to start of player list for next betting round
                self.current_player_index = 0
                self.poker_betting_round()
        else:
            self.poker_betting_round()
    
    def show_all_hands(self):
        # Clear AI frame and show all complete hands
        for widget in self.ai_frame.winfo_children():
            widget.destroy()
        
        # Show all players (including folded ones) in single row
        all_players = self.players[1:]  # Exclude human player
        for i, player in enumerate(all_players):
            status = " (FOLDED)" if player.folded else ""
            player_frame = ttk.LabelFrame(self.ai_frame, text=f"{player.name} - {player.get_hand_name()}{status}", padding="5")
            player_frame.grid(row=0, column=i, padx=10, pady=5)
            
            canvas = Canvas(player_frame, width=285, height=140, bg="green")
            canvas.grid(row=0, column=0)
            
            # Show all cards in final hand - all face-up at completion
            cards_to_show = player.hand
            for j, card in enumerate(cards_to_show):
                self.draw_card(canvas, card, j*50+10, 15, width=40, height=55, face_down=False)
            
            # Show discarded cards below - all face-up
            if player.discarded_cards:
                canvas.create_text(150, 80, text="Discarded:", font=("Arial", 8), fill="white")
                for j, card in enumerate(player.discarded_cards):
                    self.draw_card(canvas, card, j*40+10, 90, width=35, height=45, face_down=False)
            
            # Show chips in lower right corner
            chip_text = f"${player.chips}"
            if player.current_bet > 0:
                chip_text += f" (bet: ${player.current_bet})"
            canvas.create_text(270, 125, text=chip_text, font=("Arial", 10, "bold"), fill="yellow", anchor="se")
    
    def finish_poker_round(self):
        # Clear action buttons
        for widget in self.action_frame.winfo_children():
            widget.destroy()
        
        # Show all players' complete hands on main screen
        self.show_all_hands()
        
        # Find winner
        active_players = [p for p in self.players if not p.folded]
        
        if len(active_players) > 1:
            best_hand = max(active_players, key=lambda p: p.evaluate_poker_hand())
            best_eval = best_hand.evaluate_poker_hand()
            winners = [p for p in active_players if p.evaluate_poker_hand() == best_eval]
        else:
            winners = active_players
        
        # Distribute pot
        if winners:
            split_pot = self.pot // len(winners)
            for winner in winners:
                winner.chips += split_pot
                winner.total_winnings += split_pot
            
            if len(winners) == 1:
                result_text = f"Winner: {winners[0].name} with {winners[0].get_hand_name()}! Wins ${self.pot}"
            else:
                winner_names = ', '.join(w.name for w in winners)
                result_text = f"Tie! {winner_names}! Each wins ${split_pot}"
        else:
            result_text = "No winners!"
        
        self.game_status.config(text=result_text)
        
        # Automatically continue to next round check
        self.root.after(1000, self.check_game_over)
    
    def check_game_over(self):
        # Remove players with insufficient funds
        broke_players = [p for p in self.players if p.chips < self.bet_amount]
        for player in broke_players:
            if player.is_human:
                messagebox.showinfo("Game Over", "You're out of chips!")
            self.eliminated_players.append(player)
        
        self.players = [p for p in self.players if p.chips >= self.bet_amount]
        
        if len(self.players) <= 1:
            if len(self.players) == 1:
                messagebox.showinfo("Game Over", f"{self.players[0].name} wins the game!")
            else:
                messagebox.showinfo("Game Over", "Everyone is out of chips!")
            
            # Show final statistics
            stats = []
            all_players = self.players + self.eliminated_players
            for player in all_players:
                net = player.total_winnings - player.total_wagered
                stats.append(f"{player.name}: Net ${net:+}, Final ${player.chips}")
            
            messagebox.showinfo("Final Statistics", "\n".join(stats))
            return

        self.show_all_hands()
 
        # Continue to next round
        #self.game_status.config(text="Click to continue to next round")
        ttk.Button(self.action_frame, text="Next Round", command=self.start_round).grid(row=0, column=0, padx=5)
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    game = CardGameGUI()
    game.run()