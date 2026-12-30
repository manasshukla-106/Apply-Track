/* Modern interactive logic for ApplyTrack */

// Open and Close Modals
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('hidden');
        modal.classList.add('flex');
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('flex');
        modal.classList.add('hidden');
    }
}

// Toggle application card's detailed sections
function toggleCardDetails(appId) {
    const detailsDiv = document.getElementById(`card-detail-${appId}`);
    const arrowIcon = document.getElementById(`toggle-icon-${appId}`);
    
    if (detailsDiv && arrowIcon) {
        if (detailsDiv.classList.contains('hidden')) {
            detailsDiv.classList.remove('hidden');
            arrowIcon.classList.add('rotate-180');
        } else {
            detailsDiv.classList.add('hidden');
            arrowIcon.classList.remove('rotate-180');
        }
    }
}

// Setup and trigger the Edit Application Modal
function openEditModal(id, company, role, status, interviewDate, notes) {
    const editForm = document.getElementById('editApplicationForm');
    if (editForm) {
        editForm.action = `/applications/edit/${id}`;
    }
    
    const companyInput = document.getElementById('edit_company');
    const roleInput = document.getElementById('edit_role');
    const statusInput = document.getElementById('edit_status');
    const dateInput = document.getElementById('edit_interview_date');
    const notesInput = document.getElementById('edit_notes');
    
    if (companyInput) companyInput.value = company;
    if (roleInput) roleInput.value = role;
    if (statusInput) statusInput.value = status;
    if (dateInput) dateInput.value = interviewDate;
    if (notesInput) notesInput.value = notes;
    
    openModal('editApplicationModal');
}

// Setup and trigger the Delete Confirmation Modal
function openDeleteModal(id, company) {
    const deleteForm = document.getElementById('deleteApplicationForm');
    if (deleteForm) {
        deleteForm.action = `/applications/delete/${id}`;
    }
    
    const companyNamePlaceholder = document.getElementById('delete_company_name');
    if (companyNamePlaceholder) {
        companyNamePlaceholder.innerText = company;
    }
    
    openModal('deleteApplicationModal');
}

// Perform Async fetch to update status instantly
function quickUpdateStatus(appId, newStatus) {
    if (!newStatus) return;
    
    fetch(`/applications/update_status/${appId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ status: newStatus })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            // Success! Reload the list to show updated styles or status pills, or give a soft refresh
            window.location.reload();
        } else {
            alert('Failed to update status: ' + data.message);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('An error occurred while updating status. Please try again.');
    });
}

// Click outside of modals closes them
window.addEventListener('click', (event) => {
    const modals = ['addApplicationModal', 'editApplicationModal', 'deleteApplicationModal'];
    modals.forEach(modalId => {
        const modal = document.getElementById(modalId);
        if (event.target === modal) {
            closeModal(modalId);
        }
    });
});
