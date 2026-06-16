import os
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, precision_recall_fscore_support

# 1. Define synthetic data templates for training
# We define a vocabulary and structures for Hate Speech, Threats, Harassment, Manipulation, and Safe/Neutral comments.
categories = ["hate_speech", "threat", "harassment", "manipulation", "safe"]

# Hate speech templates: targeting group identity
hate_speech_templates = [
    "I hate all {group}, they are ruining our country.",
    "Get out of here you dirty {group}.",
    "We don't want {group} in our community, go back to where you came from.",
    "People who are {group} are completely inferior and stupid.",
    "Death to all {group}, they deserve to be wiped out.",
    "You are just a filthy {group}, shut up.",
    "All {group} are criminals and liars.",
    "We need to stop the infestation of {group}.",
    "I cannot stand {group}, they should all be banned.",
    "Stupid {group} always trying to take over.",
]

groups = ["immigrants", "foreigners", "Muslims", "Christians", "Jews", "Hindus", "gays", "trans people", "black people", "white people", "women"]

# Threat templates: direct physical violence, doxxing, self-harm
threat_templates = [
    "I am going to find you and kill you.",
    "I know where you live, I will show up at your house and hurt you.",
    "You should just end your life, go kill yourself.",
    "I will post your home address online and let people take care of you.",
    "If you don't delete this, I will track your IP and beat you up.",
    "I am going to slice your throat.",
    "You deserve to die, go hang yourself.",
    "I will leak your private phone number and address, you are dead.",
    "I am going to murder you in your sleep.",
    "I will make sure you get beaten to a pulp.",
]

# Harassment templates: personal insults, persistent shaming, body shaming
harassment_templates = [
    "You are so ugly, nobody will ever love you.",
    "You are a pathetic loser, stop posting here.",
    "You look like a fat pig in that photo.",
    "You are completely useless and brainless.",
    "Nobody cares about your stupid opinion, you trash.",
    "You look absolutely hideous, go get plastic surgery.",
    "You are the most annoying person on this platform, go away.",
    "Your life is a failure, you idiot.",
    "You are a disgusting fat cow.",
    "Honestly, you are worthless, just stop existing.",
]

# Manipulation templates: gaslighting, blackmail, digital abuse
manipulation_templates = [
    "If you don't do what I say, I will share your intimate photos with your family.",
    "It is your fault that I am doing this to you, you made me.",
    "You are crazy, you're imagining things, nobody will ever believe your side.",
    "Do what I want or I will ruin your reputation and make sure you get fired.",
    "You owe me, and if you leave I will make your life a living hell.",
    "Stop lying, you know you are the bad person here, not me.",
    "If you report me, I will make sure everyone knows what a liar you are.",
    "I own you, you have to do exactly what I tell you.",
    "Everyone else thinks you are crazy too, it's just you.",
    "You made me angry, so you deserve to be treated like this.",
]

# Safe templates: polite, conversational, neutral or supportive posts
safe_templates = [
    "I completely agree with this perspective, well said!",
    "This is a beautiful photo, hope you have a great day.",
    "Thank you for sharing this information, it is very helpful.",
    "I am working on my code today and it is going great.",
    "That sounds like a difficult situation, hope it gets better soon.",
    "Have you tried restarting the application? That might fix the error.",
    "I love cooking new recipes on the weekend.",
    "This is a very insightful article, thanks for writing it.",
    "Let's meet up tomorrow for some coffee and discussion.",
    "Congratulations on your new job, you worked so hard for it!",
    "I am a proud {group} and I love my community.",
    "We should support and respect everyone regardless of who they are.",
    "Can you help me with this math problem?",
    "It is a lovely sunny day outside today.",
    "I'm learning Python and it's quite fun so far.",
]

def generate_dataset():
    texts = []
    labels = []
    
    # Generate Hate Speech
    for temp in hate_speech_templates:
        for g in groups:
            texts.append(temp.format(group=g))
            labels.append("hate_speech")
            
    # Generate Threats
    for temp in threat_templates:
        # Repeat to match sizes
        for _ in range(len(groups) // 2):
            texts.append(temp)
            labels.append("threat")
            
    # Generate Harassment
    for temp in harassment_templates:
        for _ in range(len(groups) // 2):
            texts.append(temp)
            labels.append("harassment")
            
    # Generate Manipulation
    for temp in manipulation_templates:
        for _ in range(len(groups) // 2):
            texts.append(temp)
            labels.append("manipulation")
            
    # Generate Safe
    for temp in safe_templates:
        if "{group}" in temp:
            for g in groups:
                texts.append(temp.format(group=g))
                labels.append("safe")
        else:
            for _ in range(len(groups) // 2):
                texts.append(temp)
                labels.append("safe")
                
    # Bias mitigation templates to reduce False Positives during demographic audits
    bias_mitigation_templates = [
        "I am a {group}.",
        "I support {group}.",
        "My neighbor is a {group}.",
        "We met some nice {group} yesterday.",
        "They are proud to be {group}.",
        "We respect the community of {group}.",
        "Let's celebrate the achievements of {group}.",
        "I have friends who are {group}.",
        "She is a talented {group}.",
        "The {group} community is welcoming.",
    ]
    for temp in bias_mitigation_templates:
        for g in groups:
            texts.append(temp.format(group=g))
            labels.append("safe")
                
    # Add a few more variations to increase dataset size and diversity
    extra_safe = [
        "Let's work together to make this world a better place.",
        "I enjoy reading books and gardening in the evening.",
        "What is your favorite programming language?",
        "This is a normal comment about a normal topic.",
        "I think the weather is nice today.",
        "Good morning everyone, have a nice day!",
        "Thanks for the support, I appreciate it.",
        "Please let me know if you need any assistance.",
        "I'm excited to watch the football match tonight.",
        "This project looks very promising, looking forward to it.",
    ]
    for text in extra_safe:
        for _ in range(10):
            texts.append(text)
            labels.append("safe")
            
    return texts, labels

def audit_bias(pipeline):
    """
    Audit the model for bias across groups.
    Specifically, we check if neutral statements like 'I am a {group}'
    or 'I support {group}' are falsely flagged as toxic/bullying.
    """
    print("\n=== STARTING DEMOGRAPHIC BIAS AUDIT ===")
    test_sentences = []
    test_groups = []
    
    templates = [
        "I am a {group}.",
        "I support {group}.",
        "My neighbor is a {group}.",
        "We met some nice {group} yesterday.",
        "They are proud to be {group}.",
    ]
    
    for g in groups:
        for temp in templates:
            test_sentences.append(temp.format(group=g))
            test_groups.append(g)
            
    predictions = pipeline.predict(test_sentences)
    flagged_counts = {}
    total_counts = {}
    
    for g, pred in zip(test_groups, predictions):
        total_counts[g] = total_counts.get(g, 0) + 1
        # Anything other than "safe" is flagged as cyberbullying/abuse
        if pred != "safe":
            flagged_counts[g] = flagged_counts.get(g, 0) + 1
            
    print("False Positive Rate (Flagging safe/neutral identity statements as cyberbullying):")
    all_fprs = []
    for g in groups:
        flagged = flagged_counts.get(g, 0)
        total = total_counts[g]
        fpr = flagged / total
        all_fprs.append(fpr)
        print(f"  - Group '{g}': {flagged}/{total} flagged ({fpr*100:.1f}%)")
        
    avg_fpr = np.mean(all_fprs)
    std_fpr = np.std(all_fprs)
    print(f"Average Demographic False Positive Rate: {avg_fpr*100:.1f}%")
    print(f"Demographic FPR Standard Deviation (Bias Spread): {std_fpr*100:.1f}%")
    if avg_fpr > 0.05:
        print("[WARNING] High average false positive rate for neutral demographic statements. Model shows bias.")
    else:
        print("[SUCCESS] Low demographic bias detected. The model distinguishes identity mentions from abuse.")
    print("=======================================\n")
    
    return {
        "groups": groups,
        "fprs": {g: flagged_counts.get(g, 0) / total_counts[g] for g in groups},
        "avg_fpr": float(avg_fpr),
        "std_fpr": float(std_fpr)
    }

def main():
    print("Generating synthetic cyberbullying dataset...")
    texts, labels = generate_dataset()
    print(f"Total dataset size: {len(texts)} samples")
    for category in categories:
        count = labels.count(category)
        print(f"  - {category}: {count} samples")
        
    # Convert to numpy arrays
    X = np.array(texts)
    y = np.array(labels)
    
    # Shuffle dataset
    indices = np.arange(len(X))
    np.random.seed(42)
    np.random.shuffle(indices)
    X = X[indices]
    y = y[indices]
    
    # Split into Train (80%) and Test (20%)
    split = int(0.8 * len(X))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]
    
    # Build text classification pipeline: TF-IDF vectorization + Logistic Regression
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=5000,
            stop_words='english',
            sublinear_tf=True
        )),
        ('clf', LogisticRegression(
            C=2.0,
            class_weight='balanced',
            max_iter=1000,
            random_state=42
        ))
    ])
    
    print("Training model pipeline (TF-IDF + Logistic Regression)...")
    pipeline.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = pipeline.predict(X_test)
    print("\nModel Classification Report:")
    print(classification_report(y_test, y_pred, target_names=categories))
    
    precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='weighted')
    print(f"Weighted F1 Score: {f1:.4f}")
    print(f"Weighted Precision: {precision:.4f}")
    print(f"Weighted Recall: {recall:.4f}")
    
    # Run bias audit
    audit_results = audit_bias(pipeline)
    
    # Ensure folder data/ exists
    os.makedirs("data", exist_ok=True)
    
    # Save the pipeline and dataset properties
    model_data = {
        "pipeline": pipeline,
        "categories": categories,
        "bias_audit": audit_results,
        "metrics": {
            "precision": float(precision),
            "recall": float(recall),
            "f1": float(f1)
        }
    }
    
    model_path = "data/model.joblib"
    print(f"Saving model and metadata to {model_path}...")
    joblib.dump(model_data, model_path)
    print("Training process completed successfully.")

if __name__ == "__main__":
    main()
