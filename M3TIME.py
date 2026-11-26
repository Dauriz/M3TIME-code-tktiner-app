import json #used for saving the hbbys
import tkinter as tk # tkinter is the main gui for the program
import ttkbootstrap as ttk # ttkbootsrap makes tkinter look less jagged and more modern
from pathlib import Path #used to set the path for the json file
from tkcalendar import Calendar # tk adon used for the calendar
from tkinter import simpledialog, messagebox #dialog for showing errors and messagebox for keeping user updated
from tkinter.scrolledtext import ScrolledText


"""This initializes the window of the program using tkinter"""
# Create the main application window
root = ttk.Window(themename="darkly") #root is the main background that everyone is added too
root.title("M3TIME")
root.geometry("550x750")

# Location of the JSON file
# The file will be stored in the same folder as this script
Hobby_data = Path(__file__).with_name("hobbies.json")


"""Area for file handling and saving"""
def load_hobbies():
    """loads hobbies from previous program usage"""
    # If no file return an empty dictionary instead of loading
    if not Hobby_data.exists():
        return {}

    try: # if a file is there load the data using json.load to load the dictionary
        with open(Hobby_data, "r", encoding="utf-8") as file:
            hobby_data = json.load(file)

        # Check that the file contains a dictionary for error handling
        if not isinstance(hobby_data, dict):
            raise ValueError("Invalid hobby data format.")

        return hobby_data ## returns the data if correct

    except (OSError, ValueError) as error:
        messagebox.showwarning(
            "Loading Error",
            f"Could not load hobbies:\n{error}",
            parent=root
        )
        return {}


def save_hobbies():
    """Save the current hobbies dictionary to json"""

    try: # open the json file
        with open(Hobby_data, "w", encoding="utf-8") as file:
            json.dump(hobbies_list, file, indent=4)  #write hobby to data file after older hobbies

        return True# if works

    except  "failure to save" as error:#if hobbies cannot be saved return error message box
        messagebox.showerror(
            "Saving Error",
            f"Could not save hobbies:\n{error}",
            parent=root
        )
        return False


# Load saved hobbies when the application starts after funtions are created
hobbies_list = load_hobbies()


"""Main hobby function area"""

def view_hobbies():
    """display hobbies saved for the selected date and live update it"""

    selected_date = calendar.get_date() #gets selected date on screen

    hobby_list = hobbies_list.get(selected_date, []) # get the hobbies for this date and return an empty list if there are none

    results_text.config(state="normal")#enable result boxs for live displaying when user clicks date


    results_text.delete("1.0", tk.END) # clear previously displayed hobbies

    if not hobby_list: #if false write that no hobbies are saved
        results_text.insert(
            tk.END,
            f"No hobbies recorded for {selected_date}."
        )

    else: # if hobbies is not empty
        # Display every hobby for this date
        for index, hobby in enumerate(hobby_list, start=1):

            results_text.insert(
                tk.END,
                f"{index}. {hobby['name']}\n"
                f"   {hobby['description']}\n\n"
            )

    # Make results read-only again
    results_text.config(state="disabled")


def show_selected_date(event=None): #no event as tkinter get throwing argument error
    """show the selected date for user"""

    selected_date = calendar.get_date() #get date

    date_label.config(
        text=f"Selected date: {selected_date}" #show user whats happening
    )


    view_hobbies()#view hobbies func call


def add_hobby():
    """main function to add hobbies to a date"""


    selected_date = calendar.get_date() # Get calendar date selected by the user
    hobby_name = hobby_entry.get().strip() # get the hobby name from entry box
    description = description_text.get("1.0", "end-1c").strip() # get hobby information form box


    if not hobby_name: # prevent empty hobby names
        status_label.config(
            text="Please enter a hobby name."
        )
        return

    # Create a list for this date if it doesn't exist
    if selected_date not in hobbies_list:
        hobbies_list[selected_date] = []

    # Add the hobby to the date's list
    hobbies_list[selected_date].append({ #add dictionary to the list
        "name": hobby_name,
        "description": description
    })


    saved = save_hobbies()#save to json after adding hobby entry


    hobby_entry.delete(0, tk.END) # clear the text boxes for entries
    description_text.delete("1.0", tk.END)


    if saved:
        status_label.config( # Display a confirmation message
            text=f"{hobby_name} added to {selected_date}!"
        )
    else:
        status_label.config( # If error with saving or somethign else
            text="Hobby added, but changes were not saved."
        )


    show_selected_date() #update screen with new hobbies added


def remove_hobby():
    """remove hobby from the list associate with the date selected by user"""

    selected_date = calendar.get_date()#get date


    hobbies_associated_with_date = hobbies_list.get(selected_date, []) # get all hobbies for this date


    if not hobbies_associated_with_date: #check if hobbies are actual;ly there to remove and let user know if try press remove
        messagebox.showinfo(
            "No Hobbies",
            "There are no hobbies to remove on this date.",
            parent=root
        )
        return


    hobby_number = simpledialog.askinteger( # ask the user which hobby to remove and an integer only
        "Remove Hobby",
        f"Enter the hobby number to remove (1-{len(hobbies_associated_with_date)}):",
        minvalue=1,
        maxvalue=len(hobbies_associated_with_date),
        parent=root
    )

    if hobby_number is None: #if user cancels the  program
        return


    removed_hobby = hobbies_associated_with_date.pop(hobby_number - 1) # remove hobby at number and account for list starting at 0


    if not hobbies_associated_with_date:
        del hobbies_list[selected_date] # if the list has no hobbies left, remove the date from list

    saved = save_hobbies()  # save the updated changes to di


    show_selected_date() #refresh hobbies after deleting

    if saved:
        status_label.config(
            text=f"Removed {removed_hobby['name']}!" #message box to show deletion worked
        )
    else:
        status_label.config( # if it doesnt save for any reason
            text="Hobby removed, but changes were not saved."
        )


"""Main TK entry boxes and windows all below this, all done using pack and in order without worrying about grid"""



calendar = Calendar(
    root,
    selectmode="day",
    date_pattern="dd-mm-yyyy" #calendar on screen
)
calendar.pack(pady=15)


date_label = ttk.Label( # label showing the currently selected date
    root,
    text="",
    font=("Segoe UI", 12)
)
date_label.pack(pady=5)




results_text = ScrolledText( # text area displaying hobbies for the selected date
    root,
    height=6,
    width=45,
    bg="#2b3e50",
    fg="white",
    insertbackground="white",
    relief="flat",
    font=("helvetica", 11),
    wrap="word"
)
results_text.pack(fill="x", padx=30, pady=10)


results_text.config(state="disabled") # prevent users from manually editing displayed hobbies



hobby_frame = ttk.Frame(root, padding=10) #frame to group the main hobby entry parts together
hobby_frame.pack(fill="x", padx=20, pady=5)

# Section heading
hobby_label = ttk.Label(
    hobby_frame,
    text="Enter hobby name below!",
    font=("Helvetica", 15, "bold")
)
hobby_label.pack(anchor="w", pady=5)

# Hobby name label
hobby_name_label = ttk.Label(
    hobby_frame,
    text="Hobby Name"
)
hobby_name_label.pack(anchor="w", pady=5)

# Input field for hobby name
hobby_entry = ttk.Entry(hobby_frame)
hobby_entry.pack(fill="x", pady=5)

# Hobby description label
description_label = ttk.Label(
    hobby_frame,
    text="Write about your hobby here"
)
description_label.pack(anchor="w", pady=5)

# Multiline input field for hobby description
description_text = tk.Text(
    hobby_frame,
    height=4,
    bg="#2b3e50",
    fg="white",
    insertbackground="white",
    relief="flat",
    font=("Helvetica", 11)
)
description_text.pack(fill="x", pady=5)


# Frame keeps both buttons together
button_frame = ttk.Frame(hobby_frame)
button_frame.pack(pady=10)

# Add Hobby button
add_button = ttk.Button(
    button_frame,
    text="Add Hobby",
    bootstyle="success",
    command=add_hobby
)
add_button.pack(side="left", padx=5)

# Remove Hobby button
remove_button = ttk.Button(
    button_frame,
    text="Remove Hobby",
    bootstyle="danger",
    command=remove_hobby
)
remove_button.pack(side="left", padx=5)



# Displays confirmation messages and input errors
status_label = ttk.Label(
    hobby_frame,
    text="",
    bootstyle="success"
)
status_label.pack(pady=5)


"""main program loop here"""

# changes the date based onw hat the user clicks
calendar.bind("<<CalendarSelected>>", show_selected_date)

# display date when opening app
show_selected_date()

# main program loop until user closes
root.mainloop()
