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
    
    def show_numbered_hand(self):
        return "\n".join(f"{i+1}: {card}" for i, card in enumerate(self.hand))
    
    def evaluate_poker_hand(self):
        values = sorted([card.poker_value() for card in self.hand], reverse=True)
        suits = [card.suit for card in self.hand]
        
        is_flush = len(set(suits)) == 1
        is_straight = all(values[i] - values[i+1] == 1 for i in range(4))
        
        # Special case: A-2-3-4-5 straight
        if values == [14, 5, 4, 3, 2]:
            is_straight = True
            values = [5, 4, 3, 2, 1]  # Ace low
        
        value_counts = {}
        for v in values:
            value_counts[v] = value_counts.get(v, 0) + 1
        
        counts = sorted(value_counts.values(), reverse=True)
        unique_values = sorted(value_counts.keys(), key=lambda x: (value_counts[x], x), reverse=True)
        
        # Hand rankings (higher number = better hand)
        if is_straight and is_flush:
            if values[0] == 14:  # Royal flush
                return (9, values)
            return (8, values)  # Straight flush
        elif counts == [4, 1]:
            return (7, unique_values)  # Four of a kind
        elif counts == [3, 2]:
            return (6, unique_values)  # Full house
        elif is_flush:
            return (5, values)  # Flush
        elif is_straight:
            return (4, values)  # Straight
        elif counts == [3, 1, 1]:
            return (3, unique_values)  # Three of a kind
        elif counts == [2, 2, 1]:
            return (2, unique_values)  # Two pair
        elif counts == [2, 1, 1, 1]:
            return (1, unique_values)  # One pair
        else:
            return (0, values)  # High card
    
    def get_hand_name(self):
        rank, _ = self.evaluate_poker_hand()
        names = ["High Card", "One Pair", "Two Pair", "Three of a Kind", "Straight", 
                "Flush", "Full House", "Four of a Kind", "Straight Flush", "Royal Flush"]
        return names[rank]

class Game:
    def __init__(self, debug=False):
        self.deck = Deck()
        self.players = []
        self.eliminated_players = []
        self.bet_amount = 5
        self.pot = 0
        self.dealer_position = 0
        self.debug = debug
    
    def debug_print(self, message):
        if self.debug:
            print(f"[DEBUG] {message}")
    
    def setup_players(self):
        num_agents = int(input("How many computer agents (1-4)? "))
        num_agents = max(1, min(4, num_agents))
        
        agent_names = ["Mel", "Bob", "Tom", "Amy"]
        self.players = [Player("You", True)]
        for i in range(num_agents):
            self.players.append(Player(agent_names[i], skill_level=i+1))
        
        self.debug_print(f"Setup complete: {len(self.players)} players")
    
    def play_blackjack(self):
        print("\n=== NEW GAME ===")
        self.deck.reset()
        self.debug_print(f"Deck shuffled, {len(self.deck.cards)} cards")
        
        # Place bets and deduct from chips
        for player in self.players:
            player.chips -= self.bet_amount
            player.total_wagered += self.bet_amount
        self.debug_print(f"All players bet ${self.bet_amount}")
        
        # Deal initial cards
        for _ in range(2):
            for player in self.players:
                card = self.deck.deal()
                player.add_card(card)
                self.debug_print(f"{player.name} dealt {card}")
        
        # Player turn
        print(f"\nYour hand: {self.players[0].show_hand()} | Chips: ${self.players[0].chips} | Total: {self.players[0].blackjack_total()}")
        
        while self.players[0].blackjack_total() < 21:
            action = input("Hit or Stand? (h/s/q): ").lower()
            if action == 'q':
                return 'quit'
            elif action == 'h':
                card = self.deck.deal()
                self.players[0].add_card(card)
                self.debug_print(f"Player hit: {card}")
                print(f"Your hand: {self.players[0].show_hand()} | Chips: ${self.players[0].chips} | Total: {self.players[0].blackjack_total()}")
            else:
                break
        
        # Agent turns
        for player in self.players[1:]:
            while player.blackjack_total() < 17:
                card = self.deck.deal()
                player.add_card(card)
                self.debug_print(f"{player.name} hit: {card} (total: {player.blackjack_total()})")
        
        # Results
        print("\n--- Results ---")
        for player in self.players:
            total = player.blackjack_total()
            status = "BUST" if total > 21 else str(total)
            print(f"{player.name}: {player.show_hand()} ({status})")
        
        # Winner
        pot = self.bet_amount * len(self.players)
        valid_players = [(p, p.blackjack_total()) for p in self.players if p.blackjack_total() <= 21]
        if valid_players:
            max_score = max(valid_players, key=lambda x: x[1])[1]
            winners = [p for p, score in valid_players if score == max_score]
            split_pot = pot // len(winners)
            
            if len(winners) == 1:
                winners[0].chips += pot
                winners[0].total_winnings += pot
                self.debug_print(f"Winner determined: {winners[0].name}")
                print(f"\nWinner: {winners[0].name} with {max_score}! Wins ${pot}")
            else:
                for winner in winners:
                    winner.chips += split_pot
                    winner.total_winnings += split_pot
                winner_names = ', '.join(w.name for w in winners)
                self.debug_print(f"Tie between: {winner_names}")
                print(f"\nTie! {winner_names} with {max_score}! Each wins ${split_pot}")
        else:
            print("\nEveryone busted!")
        
        for player in self.players:
            player.clear_hand()
    
    def display_table_info(self, pot):
        print(f"POT: ${pot}")
        player_info = []
        for player in self.players:
            if not player.folded:
                first_two = " ".join(str(card) for card in player.hand[:2])
                player_info.append(f"{player.name}: {first_two}")
            else:
                player_info.append(f"{player.name}: FOLDED")
        print("PLAYERS: " + " | ".join(player_info))
    
    def betting_round(self, pot, is_first_round=True):
        current_bet = 0
        active_players = [p for p in self.players if not p.folded]
        betting_actions = []
        
        # Single pass through all players
        for player in active_players:
            if player.folded:
                continue
            
            if player.is_human:
                    self.display_table_info(pot)
                    print(f"\nYour hand: {player.show_hand()} | Chips: ${player.chips} | {player.get_hand_name()}")
                    
                    while True:
                        if current_bet == 0:
                            if is_first_round:
                                action = input("\nAction: (c)heck+discard (e.g. 'c34'), (b#,)et+discard (e.g. 'b3,234'), (f)old, (q)uit: ")
                            else:
                                action = input("\nAction: (c)heck, (b#) bet (e.g. 'b5'), (f)old, (q)uit: ")
                        else:
                            needed = current_bet - player.current_bet
                            action = input(f"\nAction: (c)all ${needed}, (r#) raise (e.g. 'r3'), (f)old, (q)uit: ")
                        
                        if action.lower() == 'q':
                            return 'quit'
                        elif action.lower() == 'f':
                            player.folded = True
                            player.folded_hand = player.hand[:2].copy()
                            betting_actions.append(f"{player.name} folds")
                            break
                        elif action.lower().startswith('c'):
                            discard_str = action[1:] if len(action) > 1 else ''
                            if current_bet > 0:
                                call_amount = current_bet - player.current_bet
                                if call_amount <= player.chips:
                                    player.chips -= call_amount
                                    player.current_bet = current_bet
                                    pot += call_amount
                                    betting_actions.append(f"{player.name} calls ${call_amount}")
                            else:
                                betting_actions.append(f"{player.name} checks")
                            
                            if is_first_round and discard_str:
                                indices = [int(x)-1 for x in discard_str if x.isdigit() and 1 <= int(x) <= 5]
                                if len(indices) != len(set(indices)):
                                    print("Invalid input: duplicate card positions")
                                    continue
                                if indices:
                                    sorted_hand = sorted(player.hand, key=lambda card: (card.poker_value(), card.suit.value))
                                    discarded_cards = []
                                    for i in indices:
                                        if 0 <= i < len(sorted_hand):
                                            card_to_remove = sorted_hand[i]
                                            discarded_cards.append(card_to_remove)
                                            player.hand.remove(card_to_remove)
                                    player.discarded_cards.extend(discarded_cards)
                                    new_cards = []
                                    for _ in range(len(indices)):
                                        new_card = self.deck.deal()
                                        player.add_card(new_card)
                                        new_cards.append(new_card)
                                    print(f"Discarded: {' '.join(str(card) for card in discarded_cards)}   Received: {' '.join(str(card) for card in new_cards)}")
                            break
                        elif action.lower().startswith('b') and current_bet == 0:
                            if is_first_round:
                                parts = action[1:].split(',', 1)
                                bet_amount = int(parts[0]) if parts[0].isdigit() else 1
                                bet_amount = max(1, min(10, bet_amount))
                                discard_str = parts[1] if len(parts) > 1 else ''
                            else:
                                bet_amount = int(action[1:]) if len(action) > 1 and action[1:].isdigit() else 1
                                bet_amount = max(1, min(10, bet_amount))
                                discard_str = ''
                            
                            if player.chips >= bet_amount:
                                player.chips -= bet_amount
                                player.current_bet = bet_amount
                                current_bet = bet_amount
                                pot += bet_amount
                                betting_actions.append(f"{player.name} bets ${bet_amount}")
                                
                                if is_first_round and discard_str:
                                    indices = [int(x)-1 for x in discard_str if x.isdigit() and 1 <= int(x) <= 5]
                                    if len(indices) != len(set(indices)):
                                        print("Invalid input: duplicate card positions")
                                        continue
                                    if indices:
                                        sorted_hand = sorted(player.hand, key=lambda card: (card.poker_value(), card.suit.value))
                                        discarded_cards = []
                                        for i in indices:
                                            if 0 <= i < len(sorted_hand):
                                                card_to_remove = sorted_hand[i]
                                                discarded_cards.append(card_to_remove)
                                                player.hand.remove(card_to_remove)
                                        new_cards = []
                                        for _ in range(len(indices)):
                                            new_card = self.deck.deal()
                                            player.add_card(new_card)
                                            new_cards.append(new_card)
                                        print(f"Discarded: {' '.join(str(card) for card in discarded_cards)}   Received: {' '.join(str(card) for card in new_cards)}")
                            break
                        elif action.lower().startswith('r') and current_bet > 0:
                            raise_amount = int(action[1:]) if len(action) > 1 and action[1:].isdigit() else 1
                            raise_amount = max(1, min(10, raise_amount))
                            call_amount = current_bet - player.current_bet
                            total_bet = call_amount + raise_amount
                            if total_bet <= player.chips:
                                player.chips -= total_bet
                                player.current_bet = current_bet + raise_amount
                                pot += total_bet
                                betting_actions.append(f"{player.name} raises ${raise_amount}")
                                current_bet = player.current_bet
                                break
            else:
                    # AI decides based on hand strength and visible cards in both rounds
                    hand_rank = player.evaluate_poker_hand()[0]
                    
                    # Analyze visible cards from other players
                    visible_cards = []
                    for other_player in self.players:
                        if other_player != player and not other_player.folded:
                            visible_cards.extend(other_player.hand[:2])
                    
                    # Count visible high cards and pairs
                    visible_values = [card.poker_value() for card in visible_cards]
                    high_cards_out = sum(1 for v in visible_values if v >= 11)  # J, Q, K, A
                    
                    # Adjust strategy based on skill level and visible information
                    skill_modifier = player.skill_level * 0.2
                    aggression = hand_rank + skill_modifier
                    
                    # Bluffing based on face cards (10-30% chance)
                    face_cards = sum(1 for card in player.hand[:2] if card.poker_value() >= 11)
                    bluff_chance = 0.1 + (face_cards * 0.1)  # 10% + 10% per face card
                    is_bluffing = random.random() < bluff_chance
                    if is_bluffing:
                        aggression += 1.5
                    
                    # Higher skill players consider visible cards more
                    if player.skill_level >= 3:
                        # Reduce aggression if many high cards are visible
                        if high_cards_out >= 4:
                            aggression -= 0.5
                        # Check for visible pairs that might beat us
                        for value in set(visible_values):
                            if visible_values.count(value) >= 2 and hand_rank <= 1:
                                aggression -= 0.3
                    
                    # Calculate bet amount based on aggression
                    bet_amount = min(10, max(1, int(aggression * 2)))
                    
                    # AI betting logic
                    if aggression >= 3 and current_bet == 0:  # Strong hand, bet
                        if player.chips >= bet_amount:
                            player.chips -= bet_amount
                            player.current_bet = bet_amount
                            pot += bet_amount
                            betting_actions.append(f"{player.name} bets ${bet_amount}")
                            current_bet = bet_amount
                            action_taken = True
                    elif aggression >= 2 and current_bet > 0:  # Good hand, raise
                        call_amount = current_bet - player.current_bet
                        raise_amount = min(10, max(1, int(aggression)))
                        total_bet = call_amount + raise_amount
                        if total_bet <= player.chips:
                            player.chips -= total_bet
                            player.current_bet = current_bet + raise_amount
                            pot += total_bet
                            betting_actions.append(f"{player.name} raises ${raise_amount}")
                            current_bet = player.current_bet
                            action_taken = True
                    elif aggression >= 1:  # Decent hand, call
                        call_amount = current_bet - player.current_bet
                        if call_amount <= player.chips:
                            player.chips -= call_amount
                            player.current_bet = current_bet
                            pot += call_amount
                            if current_bet > 0:
                                betting_actions.append(f"{player.name} calls ${call_amount}")
                            else:
                                betting_actions.append(f"{player.name} checks")
                    else:  # Weak hand, fold if there's a bet
                        if current_bet > 0:
                            player.folded = True
                            player.folded_hand = player.hand[:2].copy()
                            betting_actions.append(f"{player.name} folds")
                        else:
                            betting_actions.append(f"{player.name} checks")
                    

        
        # Display all betting actions on single line
        if betting_actions:
            print(" | ".join(betting_actions))
        
        return pot
    
    def play_poker(self):
        print("\n=== NEW GAME ===")
        self.deck.reset()
        
        # Reset player states
        for player in self.players:
            player.current_bet = 0
            player.folded = False
        
        # Ante up
        pot = 0
        for player in self.players:
            ante = min(self.bet_amount // 2, player.chips)
            player.chips -= ante
            player.total_wagered += ante
            pot += ante
        
        # Deal 5 cards
        for _ in range(5):
            for player in self.players:
                player.add_card(self.deck.deal())
        
        # First betting round
        result = self.betting_round(pot, is_first_round=True)
        if result == 'quit':
            return 'quit'
        pot = result
        
        # AI draw phase (human already drew during betting)
        active_players = [p for p in self.players if not p.folded and not p.is_human]
        if active_players:
            print("\n--- AI Draw Phase ---")
            draw_info = []
            for player in active_players:
                hand_rank = player.evaluate_poker_hand()[0]
                cards_to_draw = 0
                
                # Analyze visible cards for draw decisions
                visible_cards = []
                for other_player in self.players:
                    if other_player != player and not other_player.folded:
                        visible_cards.extend(other_player.hand[:2])
                
                visible_values = [card.poker_value() for card in visible_cards]
                
                discarded_cards = []
                if hand_rank == 0:  # High card - keep 2 highest, draw 3
                    values = [(card.poker_value(), card) for card in player.hand]
                    values.sort(reverse=True)
                    
                    # Higher skill players avoid keeping cards that are paired with visible cards
                    if player.skill_level >= 3:
                        filtered_values = [(v, c) for v, c in values if visible_values.count(v) < 2]
                        if len(filtered_values) >= 2:
                            values = filtered_values
                    
                    discarded_cards = [card for _, card in values[2:]]
                    player.hand = [card for _, card in values[:2]]
                    cards_to_draw = 3
                elif hand_rank == 1:  # One pair - keep pair, draw 3
                    values = [card.poker_value() for card in player.hand]
                    pair_value = max(set(values), key=values.count)
                    discarded_cards = [card for card in player.hand if card.poker_value() != pair_value]
                    player.hand = [card for card in player.hand if card.poker_value() == pair_value]
                    cards_to_draw = 3
                elif hand_rank == 2:  # Two pair - keep pairs, draw 1
                    values = [card.poker_value() for card in player.hand]
                    pair_values = [v for v in set(values) if values.count(v) == 2]
                    discarded_cards = [card for card in player.hand if card.poker_value() not in pair_values]
                    player.hand = [card for card in player.hand if card.poker_value() in pair_values]
                    cards_to_draw = 1
                elif hand_rank == 3:  # Three of a kind - keep trips, draw 2
                    values = [card.poker_value() for card in player.hand]
                    trip_value = max(set(values), key=values.count)
                    discarded_cards = [card for card in player.hand if card.poker_value() != trip_value]
                    player.hand = [card for card in player.hand if card.poker_value() == trip_value]
                    cards_to_draw = 2
                
                player.discarded_cards.extend(discarded_cards)
                for _ in range(cards_to_draw):
                    player.add_card(self.deck.deal())
                
                draw_info.append(f"{player.name} {cards_to_draw}")
            
            print(" | ".join(draw_info))
            
        # Second betting round (no discarding allowed)
        active_players = [p for p in self.players if not p.folded]
        if len(active_players) > 1:
            print("\n--- Second Betting Round ---")
            for player in self.players:
                player.current_bet = 0
            result = self.betting_round(pot, is_first_round=False)
            if result == 'quit':
                return 'quit'
            pot = result
        
        # Verify all players have matched the current bet
        active_players = [p for p in self.players if not p.folded]
        if len(active_players) > 1:
            current_bet = max(p.current_bet for p in active_players)
            unmatched_players = [p for p in active_players if p.current_bet < current_bet]
            
            for player in unmatched_players:
                call_amount = current_bet - player.current_bet
                if player.is_human:
                    action = input(f"\n{player.name}, you must call ${call_amount} or fold (c/f): ")
                    if action.lower() == 'f':
                        player.folded = True
                        print(f"{player.name} folds")
                    else:
                        player.chips -= call_amount
                        player.current_bet = current_bet
                        pot += call_amount
                        print(f"{player.name} calls ${call_amount}")
                else:
                    if call_amount <= player.chips:
                        player.chips -= call_amount
                        player.current_bet = current_bet
                        pot += call_amount
                        print(f"{player.name} calls ${call_amount}")
                    else:
                        player.folded = True
                        print(f"{player.name} folds (insufficient chips)")
        
        # Showdown
        active_players = [p for p in self.players if not p.folded]
        if len(active_players) > 1:
            print("\n--- Showdown ---")
            for player in active_players:
                hand_eval = player.evaluate_poker_hand()
                discarded_str = f" | Discarded: {' '.join(str(card) for card in player.discarded_cards)}" if player.discarded_cards else ""
                print(f"{player.name}: {player.show_hand()} ({player.get_hand_name()}){discarded_str}")
        
        # Show folded players' complete hands
        folded_players = [p for p in self.players if p.folded]
        if folded_players:
            print("\n--- Folded Players' Complete Hands ---")
            for player in folded_players:
                discarded_str = f" | Discarded: {' '.join(str(card) for card in player.discarded_cards)}" if player.discarded_cards else ""
                print(f"{player.name}: {player.show_hand()} ({player.get_hand_name()}){discarded_str}")
        
        # Find winner
        if len(active_players) > 1:
            best_hand = max(active_players, key=lambda p: p.evaluate_poker_hand())
            best_eval = best_hand.evaluate_poker_hand()
            winners = [p for p in active_players if p.evaluate_poker_hand() == best_eval]
        else:
            winners = active_players
        
        # Distribute pot
        if winners:
            split_pot = pot // len(winners)
            for winner in winners:
                winner.chips += split_pot
                winner.total_winnings += split_pot
            
            if len(winners) == 1:
                print(f"\nWinner: {winners[0].name} with {winners[0].get_hand_name()}! Wins ${pot}")
            else:
                winner_names = ', '.join(w.name for w in winners)
                print(f"\nTie! {winner_names}! Each wins ${split_pot}")
        
        # Clear hands and reset bets
        for player in self.players:
            player.clear_hand()
            player.current_bet = 0
    
    def play(self):
        print("Welcome to Multiplayer Cards!")
        self.setup_players()
        
        # Choose game type once
        game_choice = input("\nChoose game: (1) Blackjack (2) Poker (q) Quit: ")
        if game_choice.lower() == 'q':
            print("Thanks for playing!")
            return
        
        game_type = 'blackjack' if game_choice == '1' else 'poker' if game_choice == '2' else None
        if not game_type:
            print("Invalid choice. Exiting.")
            return
        
        # Continue playing the same game until quit or game over
        while len(self.players) > 1:
            # Show current chip counts
            print(f"\nChip counts: {', '.join(f'{p.name}: ${p.chips}' for p in self.players)}")
            
            # Remove players with insufficient funds
            broke_players = [p for p in self.players if p.chips < self.bet_amount]
            for player in broke_players:
                print(f"{player.name} is eliminated (insufficient funds)!")
                self.eliminated_players.append(player)
            self.players = [p for p in self.players if p.chips >= self.bet_amount]
            
            if len(self.players) <= 1:
                break
            
            # Play the chosen game
            if game_type == 'blackjack':
                result = self.play_blackjack()
            else:
                result = self.play_poker()
            
            if result == 'quit':
                break
        
        # Game over
        if len(self.players) == 1:
            print(f"\n🎉 GAME OVER! {self.players[0].name} is the last player standing with ${self.players[0].chips}!")
        elif len(self.players) == 0:
            print("\n💸 Everyone is out of money!")
     
        # Final statistics
        print("\n=== FINAL STATISTICS ===")
        all_players = self.players + self.eliminated_players
        for player in all_players:
            net = player.total_winnings - player.total_wagered
            print(f"{player.name}: Wagered ${player.total_wagered}, Won ${player.total_winnings}, Net: ${net:+}, Final: ${player.chips}")
        
        print("Thanks for playing!")

if __name__ == "__main__":
    game = Game()
    game.play()


