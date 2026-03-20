"""
HMM Model Engine - Weather State Prediction
Implements Hidden Markov Model training, prediction, and analytics using hmmlearn.
"""

import numpy as np
from typing import Dict, Tuple, Optional
from hmmlearn import hmm
import warnings
warnings.filterwarnings('ignore')


class WeatherHMM:
    """Hidden Markov Model for weather state prediction."""
    
    STATE_NAMES = ['Stable', 'Transitional', 'Volatile']
    
    def __init__(self, n_states: int = 3, n_observations: Optional[int] = None):
        """
        Initialize HMM model.
        
        Args:
            n_states: Number of hidden states (default: 3)
            n_observations: Number of unique observations (set during training if None)
        """
        self.n_states = n_states
        self.n_observations = n_observations
        self.model: Optional[hmm.MultinomialHMM] = None
        self.is_trained = False
        self.log_likelihood = None
        
    def train_model(self, observations: np.ndarray) -> float:
        """
        Train the HMM on observed data.
        
        Args:
            observations: Array of integer-encoded observations
            
        Returns:
            Log-likelihood of the trained model
        """
        # Determine number of unique observations
        if self.n_observations is None:
            self.n_observations = len(np.unique(observations))
        
        # Reshape for hmmlearn (requires 2D array)
        obs_reshaped = observations.reshape(-1, 1)
        
        # Create and configure model
        self.model = hmm.MultinomialHMM(
            n_components=self.n_states,
            n_iter=100,
            random_state=42,
            verbose=False
        )
        
        # Train model
        self.model.fit(obs_reshaped)
        
        # Calculate log-likelihood
        self.log_likelihood = self.model.score(obs_reshaped)
        self.is_trained = True
        
        print(f"✓ HMM trained successfully")
        print(f"  - States: {self.n_states}")
        print(f"  - Observations: {self.n_observations}")
        print(f"  - Log-likelihood: {self.log_likelihood:.2f}")
        
        return self.log_likelihood
    
    def predict_sequence(self, observations: np.ndarray) -> np.ndarray:
        """
        Predict hidden state sequence using Viterbi algorithm.
        
        Args:
            observations: Array of integer-encoded observations
            
        Returns:
            Array of predicted hidden states (0 to n_states-1)
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        obs_reshaped = observations.reshape(-1, 1)
        
        # Use Viterbi algorithm to find most likely state sequence
        predicted_states = self.model.predict(obs_reshaped)
        
        return predicted_states
    
    def get_transition_matrix(self) -> np.ndarray:
        """
        Get state transition probability matrix.
        
        Returns:
            Matrix where element [i,j] is P(state_j | state_i)
        """
        if not self.is_trained:
            raise ValueError("Model must be trained to get transition matrix")
        
        return self.model.transmat_
    
    def get_emission_matrix(self) -> np.ndarray:
        """
        Get observation emission probability matrix.
        
        Returns:
            Matrix where element [i,j] is P(observation_j | state_i)
        """
        if not self.is_trained:
            raise ValueError("Model must be trained to get emission matrix")
        
        return self.model.emissionprob_
    
    def predict_next_state(
        self,
        current_observations: np.ndarray,
        horizon: int = 1
    ) -> Dict[str, any]:
        """
        Predict next N states based on current observation sequence.
        
        Args:
            current_observations: Recent observation sequence
            horizon: Number of steps to predict ahead (1-5 days)
            
        Returns:
            Dictionary with predictions and probabilities
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        # Get current state from recent observations
        obs_reshaped = current_observations.reshape(-1, 1)
        current_state = self.model.predict(obs_reshaped)[-1]
        
        # Get transition matrix
        trans_matrix = self.get_transition_matrix()
        
        # Predict future states
        predictions = []
        probabilities = []
        state = current_state
        
        for step in range(horizon):
            # Get transition probabilities from current state
            next_state_probs = trans_matrix[state]
            
            # Most likely next state
            next_state = np.argmax(next_state_probs)
            confidence = next_state_probs[next_state]
            
            predictions.append(next_state)
            probabilities.append(confidence)
            
            # Update state for next iteration
            state = next_state
        
        # Format results
        results = {
            'current_state': int(current_state),
            'current_state_name': self.STATE_NAMES[current_state],
            'predictions': predictions,
            'prediction_names': [self.STATE_NAMES[s] for s in predictions],
            'probabilities': probabilities,
            'horizon': horizon
        }
        
        return results
    
    def calculate_confidence(self, observations: np.ndarray) -> float:
        """
        Calculate model confidence on given observations.
        
        Confidence is based on the log-likelihood normalized by sequence length.
        
        Args:
            observations: Array of observations
            
        Returns:
            Confidence score (0-1 scale, higher is better)
        """
        if not self.is_trained:
            raise ValueError("Model must be trained to calculate confidence")
        
        obs_reshaped = observations.reshape(-1, 1)
        log_likelihood = self.model.score(obs_reshaped)
        
        # Normalize by sequence length and convert to 0-1 scale
        # Note: log-likelihood is negative, so we use exponential
        normalized_ll = log_likelihood / len(observations)
        confidence = min(1.0, max(0.0, np.exp(normalized_ll / 10)))
        
        return confidence
    
    def get_state_probabilities(
        self,
        observations: np.ndarray
    ) -> np.ndarray:
        """
        Get probability distribution over states for each observation.
        
        Args:
            observations: Array of observations
            
        Returns:
            Array of shape (n_observations, n_states) with state probabilities
        """
        if not self.is_trained:
            raise ValueError("Model must be trained to get state probabilities")
        
        obs_reshaped = observations.reshape(-1, 1)
        
        # Compute posterior probabilities (forward-backward algorithm)
        posteriors = self.model.predict_proba(obs_reshaped)
        
        return posteriors
    
    def evaluate_predictions(
        self,
        observations: np.ndarray,
        true_states: np.ndarray
    ) -> Dict[str, float]:
        """
        Evaluate model predictions against true states.
        
        Args:
            observations: Test observations
            true_states: True hidden states (if available)
            
        Returns:
            Dictionary with evaluation metrics
        """
        predicted_states = self.predict_sequence(observations)
        
        # Calculate accuracy
        accuracy = np.mean(predicted_states == true_states)
        
        # Calculate per-state accuracy
        state_accuracy = {}
        for state_idx in range(self.n_states):
            state_mask = true_states == state_idx
            if state_mask.sum() > 0:
                state_acc = np.mean(predicted_states[state_mask] == state_idx)
                state_accuracy[self.STATE_NAMES[state_idx]] = state_acc
        
        # Confusion matrix
        confusion = np.zeros((self.n_states, self.n_states))
        for true, pred in zip(true_states, predicted_states):
            confusion[true, pred] += 1
        
        return {
            'accuracy': accuracy,
            'state_accuracy': state_accuracy,
            'confusion_matrix': confusion
        }
    
    def get_model_summary(self) -> Dict[str, any]:
        """
        Get comprehensive model summary.
        
        Returns:
            Dictionary with model parameters and statistics
        """
        if not self.is_trained:
            return {'trained': False}
        
        trans_matrix = self.get_transition_matrix()
        
        # Find most stable and most volatile states
        diagonal_probs = np.diag(trans_matrix)
        most_stable_state = np.argmax(diagonal_probs)
        most_volatile_state = np.argmin(diagonal_probs)
        
        return {
            'trained': True,
            'n_states': self.n_states,
            'n_observations': self.n_observations,
            'log_likelihood': self.log_likelihood,
            'transition_matrix': trans_matrix,
            'state_names': self.STATE_NAMES,
            'most_stable_state': self.STATE_NAMES[most_stable_state],
            'most_volatile_state': self.STATE_NAMES[most_volatile_state],
            'self_transition_probs': diagonal_probs
        }


# Example usage
if __name__ == "__main__":
    # Test with synthetic data
    print("Testing WeatherHMM...")
    
    # Create synthetic observations (0-9)
    np.random.seed(42)
    test_obs = np.random.randint(0, 10, size=100)
    
    # Train model
    weather_hmm = WeatherHMM(n_states=3)
    log_likelihood = weather_hmm.train_model(test_obs)
    
    # Get predictions
    predictions = weather_hmm.predict_sequence(test_obs[:20])
    print(f"\nPredicted states for first 20 observations: {predictions}")
    
    # Get transition matrix
    trans_matrix = weather_hmm.get_transition_matrix()
    print(f"\nTransition Matrix:\n{trans_matrix}")
    
    # Predict next states
    next_prediction = weather_hmm.predict_next_state(test_obs[-10:], horizon=3)
    print(f"\nNext 3-day prediction: {next_prediction['prediction_names']}")
    print(f"Probabilities: {[f'{p:.2%}' for p in next_prediction['probabilities']]}")
    
    # Model summary
    summary = weather_hmm.get_model_summary()
    print(f"\nModel Summary:")
    print(f"  Most Stable State: {summary['most_stable_state']}")
    print(f"  Most Volatile State: {summary['most_volatile_state']}")
