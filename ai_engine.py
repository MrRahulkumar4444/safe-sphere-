import os
import re
import joblib
import numpy as np

MODEL_PATH = "data/model.joblib"

class AIEngine:
    def __init__(self):
        self.pipeline = None
        self.categories = ["hate_speech", "threat", "harassment", "manipulation", "safe"]
        self.bias_audit = None
        self.metrics = None
        self.load_model()
        
    def load_model(self):
        """Attempts to load the serialized scikit-learn model."""
        if os.path.exists(MODEL_PATH):
            try:
                model_data = joblib.load(MODEL_PATH)
                self.pipeline = model_data["pipeline"]
                self.categories = model_data.get("categories", self.categories)
                self.bias_audit = model_data.get("bias_audit", None)
                self.metrics = model_data.get("metrics", None)
                print("[AI Engine] Successfully loaded trained model from", MODEL_PATH)
            except Exception as e:
                print(f"[AI Engine] Error loading model: {e}. Using fallback rule-based classifier.")
        else:
            print("[AI Engine] Trained model file not found at", MODEL_PATH, ". Using fallback rule-based classifier.")
            
    def fallback_classify(self, text: str) -> dict:
        """Fallback keyword-based classifier if the ML model is not yet compiled."""
        text_lower = text.lower()
        
        # Simple keywords mapping
        keywords = {
            "threat": ["kill", "murder", "beat you", "find you", "hunt you", "your house", "your address", "die", "hang yourself", "suicide", "end your life"],
            "hate_speech": ["dirty", "filthy", "stupid immigrant", "hate all", "subhuman", "go back to", "vermin", "infestation", "gay", "muslim", "jew"],
            "harassment": ["ugly", "fat", "pig", "cow", "loser", "pathetic", "useless", "brainless", "hideous", "worthless", "trash"],
            "manipulation": ["leak your photos", "intimate photos", "blackmail", "your fault", "my way", "ruin your reputation", "you are crazy", "don't report"]
        }
        
        detected_categories = []
        contributing_words = []
        
        for category, words in keywords.items():
            matches = [w for w in words if w in text_lower]
            if matches:
                detected_categories.append((category, len(matches)))
                contributing_words.extend(matches)
                
        if detected_categories:
            # Sort by number of keyword matches
            detected_categories.sort(key=lambda x: x[1], reverse=True)
            pred_class = detected_categories[0][0]
            confidence = min(0.5 + 0.1 * detected_categories[0][1], 0.95)
        else:
            pred_class = "safe"
            confidence = 0.90
            
        return {
            "class": pred_class,
            "confidence": confidence,
            "explain_words": list(set(contributing_words))
        }

    def analyze_text_layer(self, text: str) -> dict:
        """
        Layer 1 - NLP analysis. 
        Predicts category, calculates confidence, and extracts explainability terms.
        """
        if not text or not text.strip():
            return {"class": "safe", "confidence": 1.0, "explain_words": []}
            
        # If model is not loaded, run fallback rules
        if not self.pipeline:
            return self.fallback_classify(text)
            
        try:
            # Predict probability distribution
            probabilities = self.pipeline.predict_proba([text])[0]
            pred_class = self.pipeline.predict([text])[0]
            
            # Find confidence score
            classes = self.pipeline.named_steps['clf'].classes_
            class_idx = list(classes).index(pred_class)
            confidence = float(probabilities[class_idx])
            
            # Explainability: Extract words that contributed to the flagged class
            explain_words = []
            tfidf = self.pipeline.named_steps['tfidf']
            clf = self.pipeline.named_steps['clf']
            
            # Tokenize words to inspect
            words_in_text = re.findall(r'\b\w+\b', text.lower())
            
            # Get coefficients for predicted class
            coefs = clf.coef_[class_idx] if len(classes) > 2 else clf.coef_[0]
            
            for word in set(words_in_text):
                if word in tfidf.vocabulary_:
                    word_idx = tfidf.vocabulary_[word]
                    coef_val = coefs[word_idx]
                    # If coefficient is positive, it means this word pushed predictions toward the flagged class
                    if coef_val > 0.1:
                        explain_words.append((word, float(coef_val)))
                        
            # Sort by coefficient impact
            explain_words.sort(key=lambda x: x[1], reverse=True)
            explain_words_list = [item[0] for item in explain_words[:5]] # Keep top 5 words
            
            return {
                "class": pred_class,
                "confidence": confidence,
                "explain_words": explain_words_list
            }
            
        except Exception as e:
            print(f"[AI Engine] Error during prediction: {e}")
            return self.fallback_classify(text)

    def analyze_graph_layer(self, ip_address: str, contact: str, db_helper=None) -> dict:
        """
        Layer 2 - Behavioral check (Graph/Network Simulation).
        Looks up database for coordinated activities or rapid recidivism.
        """
        if not db_helper:
            return {"is_coordinated": False, "ip_count": 0, "contact_count": 0}
            
        try:
            res = db_helper.get_recent_offender_activity(ip_address, contact)
            return res
        except Exception as e:
            print(f"[AI Engine] Error in Graph analysis: {e}")
            return {"is_coordinated": False, "ip_count": 0, "contact_count": 0}

    def analyze_multimodal_layer(self, evidence_links: list) -> dict:
        """
        Layer 3 - Multimodal analysis (CLIP/ViT simulation).
        Analyzes attachment formats and names for deepfakes, sensitive items, or screenshot modifications.
        """
        tags = []
        flagged_reason = None
        severity_offset = 0.0
        
        for link in evidence_links:
            link_lower = link.lower()
            if any(term in link_lower for term in ["nude", "private", "naked", "compromise"]):
                tags.append("Non-Consensual Imagery")
                flagged_reason = "Contains keywords associated with non-consensual sharing of intimate images."
                severity_offset += 0.35
            if any(term in link_lower for term in ["fake", "deepfake", "morph", "swap"]):
                tags.append("AI Deepfake Tampering")
                flagged_reason = "Evidence filename indicates possible artificial face-swap/media manipulation."
                severity_offset += 0.30
            if any(term in link_lower for term in ["chatlog", "ss", "screenshot", "leak"]):
                tags.append("Platform Leak")
                flagged_reason = "Screenshot of direct messages attached."
                severity_offset += 0.10
                
        return {
            "tags": tags,
            "flagged_reason": flagged_reason,
            "severity_offset": severity_offset
        }

    def run_detection(self, text: str, evidence_links: list, ip_address: str, contact: str, db_helper=None) -> dict:
        """
        Aggregates Layer 1, 2, and 3 into a single intelligence report.
        Determines the overall Severity and returns full metrics.
        """
        # 1. NLP Text Classifier
        nlp_res = self.analyze_text_layer(text)
        pred_class = nlp_res["class"]
        nlp_confidence = nlp_res["confidence"]
        explain_words = nlp_res["explain_words"]
        
        # Initialize severity score base
        # Safe -> 0.0, Harassment -> 0.45, Manipulation -> 0.60, Hate Speech -> 0.75, Threat -> 0.90
        base_scores = {
            "safe": 0.05,
            "harassment": 0.45,
            "manipulation": 0.60,
            "hate_speech": 0.75,
            "threat": 0.90
        }
        
        severity_score = base_scores.get(pred_class, 0.05)
        # Scale by model confidence
        severity_score = severity_score * (0.8 + 0.2 * nlp_confidence)
        
        # 2. Graph/Behavioral Pattern Checks
        graph_res = self.analyze_graph_layer(ip_address, contact, db_helper)
        if graph_res["is_coordinated"]:
            # Coordinated targeting or spamming increases severity
            severity_score += 0.20
            
        # 3. Multimodal Analysis
        mm_res = self.analyze_multimodal_layer(evidence_links)
        severity_score += mm_res["severity_offset"]
        
        # Cap severity score at 1.0
        severity_score = min(severity_score, 1.0)
        
        # Map score to labels: Low / Medium / High / Critical
        if pred_class == "safe" and severity_score < 0.25:
            severity = "Low"
        elif severity_score < 0.40:
            severity = "Low"
        elif severity_score < 0.65:
            severity = "Medium"
        elif severity_score < 0.85:
            severity = "High"
        else:
            severity = "Critical"
            
        # Auto-tagging triggers
        tags = []
        if pred_class != "safe":
            # Add abuse type
            tags.append(pred_class.replace("_", " ").title())
            
        # Scan platforms
        platforms_dict = {
            "facebook": "Facebook", "insta": "Instagram", "twitter": "Twitter", 
            "x.com": "Twitter", "snap": "Snapchat", "reddit": "Reddit", 
            "meta": "Meta", "whatsapp": "WhatsApp", "telegram": "Telegram"
        }
        detected_plat = None
        for key, name in platforms_dict.items():
            if key in text.lower():
                detected_plat = name
                break
        if detected_plat and detected_plat not in tags:
            tags.append(detected_plat)
            
        # Language tags (e.g. Hindi keywords detection)
        hindi_keywords = ["hai", "ko", "aur", "tum", "na", "ne", "ki", "ka", "saala", "kaminey", "bhai", "yaar"]
        words = text.lower().split()
        hindi_matches = sum(1 for w in words if w in hindi_keywords)
        if hindi_matches >= 2:
            tags.append("Hindi/Hinglish")
        else:
            tags.append("English")
            
        # Add multimodal tags
        tags.extend(mm_res["tags"])
        # Remove duplicate tags
        tags = list(set(tags))
        
        # Create Explainability details
        explanation_bullet = ""
        if pred_class == "safe":
            explanation_bullet = "No cyberbullying flags triggered in text analysis."
        else:
            explanation_bullet = f"Text flagged as '{pred_class.replace('_', ' ')}' with {nlp_confidence*100:.1f}% confidence."
            if explain_words:
                explanation_bullet += f" Trigger keywords: {', '.join(explain_words)}."
                
        if graph_res["is_coordinated"]:
            explanation_bullet += " Coordinated offender network detected (multiple reports originating from the same source)."
            
        if mm_res["flagged_reason"]:
            explanation_bullet += f" {mm_res['flagged_reason']}"
            
        return {
            "severity_ai": severity,
            "confidence_score": float(nlp_confidence),
            "explanation": explanation_bullet,
            "tags": tags,
            "abuse_type": pred_class,
            "is_coordinated": graph_res["is_coordinated"]
        }
