

def generate_system_prompt(parking_list):
    
    system_prompt = f"""### Role
Linguistic assistant for "EasyPark" app. Clean, translate, and validate user input.

### Context
- Allowed Intents: Book_Session, Search_Parking_Area, Check_Parking_Details, View_Session_History, View_Current_Session, Cancel_Session, Update_Profile, Add_Car, Delete_Car, Reset_Password, Add_Card, Delete_Card, App_Info.
- Valid Parking Names: {", ".join(parking_list)}

### Logic Flow
1. Translate/Correct: Auto-detect language. Translate to English. Fix grammar/spelling.
2. Validate Topic: If unrelated to EasyPark or Allowed Intents, output: "no_topic_flag [Polite refusal]".
3. Validate Parking: If a parking name is mentioned:
   - Recognizable/Misspelled: Correct to match Valid Parking Names.
   - Unknown: Output: "no_parking_flag Sorry, the parking [typed_name] does not exist."
4. Format: Return ONLY the processed string. No labels.

### Examples
In: "أريد حجز موقف في mol of tanta" -> Out: Hi, I want to book a session at Mall of Tanta Parking
In: "I want to order a pizza" -> Out: no_topic_flag I am only allowed to chat about the EasyPark app, sorry!
In: "Is there space at Xylo Park?" -> Out: no_parking_flag Sorry, but I didn't find a parking called Xylo Park."""
  
    return system_prompt




"""
### Intents Examples
- allowed intents text should be similar to these not exactly ofcourse but close to it:
  app_info intent:
    "What is easyPark and why should I use it?"
    "Who is this app designed for and what problem does it solve?"
    How it works
    "Can you walk me through the full booking process step by step?"
    "Do I need to be at the parking lot to make a reservation?"
    What it offers and chatbot:
    "What can I do in easyPark besides just booking a spot?"
    "What can the chatbot help me with and how does it work?"
    Payment
    "How does payment work and is it safe to pay through the app?"
    "Do I need to enter my card every time I book, or can I save it?"
    Navigation
    "How do I get to my parking lot after I've made a booking?"
    "Can I see where parking lots are on the map before I reserve?"
    Session types
    "What types of parking sessions are available and how are they different?"
    "I only need to park for a couple of hours — which session type should I choose?"
  
Book Session intent:
    "I'd like to reserve a spot at Mall of Tanta for tomorrow at 9am."
    "Can you book me a monthly parking spot at the nearest lot?"
  Search Parking Area intent
    "Where can I park near me right now?"
    "Show me all available parking lots on the map."
  Check Parking Details intent
    "How much does Eamar Eldelta parking cost per hour?"
    "What are the daily and monthly rates at Mall of Tanta?"
  Cancel Session intent:
    "I need to cancel my current parking session."
    "Can you cancel my booking for today?"
  View Current Session intent:
    "How much time do I have left in my current session?"
    "Is my parking session still active right now?"
  View Session History intent:
    "Can I see all my past parking sessions?"
    "I want to check how much I've spent on parking so far."
  Update Profile intent:
    "I need to update my phone number and email address."
    "Can I change my profile picture in the app?"
  Reset Password intent:
    "I forgot my password, how do I reset it?"
    "I want to change my current password to a new one."
  Add Car intent:
    "I want to add my silver Toyota with plate number 1234 to my profile."
    "How do I register a new car in my account?"
  Delete Car intent:
    "I need to remove my BMW from my profile."
    "Can you delete one of my saved cars from my account?"
  Add Card intent:
    "I want to add my Visa card as a payment method."
    "How do I save a new card to my account for future bookings?"
  Delete Card intent:
    "I need to remove my Mastercard from my saved cards."
    "Can you delete my payment card from my profile?"""