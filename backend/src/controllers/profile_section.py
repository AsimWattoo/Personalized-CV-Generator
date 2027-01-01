
from fastapi import HTTPException
from src.models import ProfileSection, ProfileSectionType
from src.dependencies import ProfileSectionRepoDep
from src.dtos import ProfileSectionCreateUpdateDTO

#--------------------- Utils -------------------------#

def shift_sections(user_id: int, order: int, sections: list[ProfileSection], repo: ProfileSectionRepoDep, section_prev_order: int | None = None):
    has_shifted_forward = section_prev_order is not None and section_prev_order < order
    for section in sections:
        if not has_shifted_forward and section.order >= order and (section_prev_order is None or (section_prev_order is not None and section.order < section_prev_order)):
            section.order += 1
            repo.update(user_id, { "id": section.id }, { "order": section.order })
        elif has_shifted_forward and section.order > section_prev_order and section.order <= order:
            section.order -= 1
            repo.update(user_id, { "id": section.id }, { "order": section.order })
            
def shift_sections_backward(user_id: int, order: int, sections: list[ProfileSection], repo: ProfileSectionRepoDep):
    for section in sections:
        if section.order > order:
            section.order -= 1
            repo.update(user_id, { "id": section.id }, { "order": section.order })

def max_order_assignable(sections: list[ProfileSection]) -> int:
   return len(sections) + 1

#--------------------- Routes ------------------------#

def get_user_profile_sections(user_id: int, repo: ProfileSectionRepoDep):
    return repo.get_all(user_id, {}, order_by="order")

def create_or_update_section(user_id: int, type: ProfileSectionType, dto: ProfileSectionCreateUpdateDTO, repo: ProfileSectionRepoDep):
    existing_sections = repo.get_all(user_id, {}, order_by="order")
    # determines whether the specified order has been occupied by some other section or not
    is_order_occupied = False
    existing_section_of_type: ProfileSection = None
    section: ProfileSection
    max_order = max_order_assignable(existing_sections)

    dto.order = dto.order if dto.order <= max_order else max_order

    for section in existing_sections:
        if section.order == dto.order and section.type != type:
            is_order_occupied = True

        if section.type == type:
            existing_section_of_type = section

    if existing_section_of_type is None:

        if is_order_occupied:
            # Finding sections to shift
            shift_sections(user_id, dto.order, existing_sections, repo)

        section = repo.create(user_id, type, dto.order, dto.data)
    else:

        if is_order_occupied:
            shift_sections(user_id, dto.order, existing_sections, repo, section_prev_order=existing_section_of_type.order)

        section = repo.update(user_id,{ "id": existing_section_of_type.id }, { "order": dto.order, "data": dto.data })

    return section

def delete_section(user_id: int, id: int, repo: ProfileSectionRepoDep):
    profile_sections = repo.get_all(user_id, {}, order_by="order")

    has_deleted = repo.delete(id, user_id)

    if has_deleted == False:
        raise HTTPException(status_code=404, detail="Profile section not found")

    profile_section_to_delete: ProfileSection = None
    for profile_section in profile_sections:
        if profile_section.id == id:
            profile_section_to_delete = profile_section
            break

    shift_sections_backward(user_id, profile_section_to_delete.order, profile_sections, repo)

    return {
        "message": "Profile section deleted successfully"     
    }    

    