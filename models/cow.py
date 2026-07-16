import config.constants as constants


class Cow:
    
    def __init__(self, cow_id, breed, sex, date_of_birth,
                 color, horn_status, purchase_price, purchase_date ):
        

        if breed not in constants.BREED_DATA:
            raise ValueError(f"Invalid breed: {breed}")

        if sex not in constants.SEXES:
            raise ValueError(f"Invalid sex: {sex}")

        if color not in constants.COLORS:
            raise ValueError(f"Invalid color: {color}")

        if horn_status not in constants.HORN_STATUSES:
            raise ValueError(f"Invalid horn status: {horn_status}")
        
        #identity
        self.id = cow_id
        self.cow_id = cow_id
        self.breed = breed 
        self.breed_data = constants.BREED_DATA[breed]         
        self.sex = sex
        self.date_of_birth = date_of_birth
        self.color = color
        self.horn_status = horn_status
        self.purchase_price = purchase_price
        self.purchase_date = purchase_date
        self.iso_tag = self.generate_iso_tag(cow_id)


    def generate_iso_tag(self, cow_id):

        self.country_code = constants.COUNTRY_CODES["Germany"] 
        self.farm_code="0001"

        return f"{self.country_code}{self.farm_code}{cow_id:06d}"
    

    @property
    def age_in_months(self):
        from datetime import datetime
        today = datetime.now().date()
        age_in_months = (today.year - self.date_of_birth.year) * 12 + (today.month - self.date_of_birth.month)
        return age_in_months
    
    @property
    def age_in_years(self):
        from datetime import datetime
        today = datetime.now().date()
        age_in_years = today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        return age_in_years