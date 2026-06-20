/**
 * B019 Manday Distribution Auto-Calculation
 * Handles fetching B012 manday data and auto-filling B019 fields
 */

(function() {
    'use strict';

    const B019MandayCalculator = {
        /**
         * Initialize the calculator for B019 form
         */
        init: function() {
            this.setupEventListeners();
        },

        /**
         * Setup event listeners for B012 selection and manual updates
         */
        setupEventListeners: function() {
            const b012SelectElement = document.getElementById('b012_id_hidden') || document.querySelector('select[name="b012_id"]');
            const autoCalculateButton = document.getElementById('autoCalculateMandaysButton');

            if (b012SelectElement) {
                b012SelectElement.addEventListener('change', (e) => {
                    const b012Id = e.target.value;
                    if (b012Id) {
                        this.calculateAndFillMandays(b012Id);
                    }
                });
            }

            if (autoCalculateButton) {
                autoCalculateButton.addEventListener('click', () => {
                    const b012Id = document.getElementById('b012_id_hidden')?.value || 
                                   document.querySelector('select[name="b012_id"]')?.value;
                    if (b012Id) {
                        this.calculateAndFillMandays(b012Id);
                    } else {
                        alert('Please select a B012 form first.');
                    }
                });
            }
        },

        /**
         * Fetch manday calculation from backend
         */
        calculateAndFillMandays: function(b012Id) {
            const url = '/b019/calculate-mandays/?b012_id=' + encodeURIComponent(b012Id);

            fetch(url)
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        this.applyCalculatedMandays(data.data);
                        this.showSuccessMessage('Manday distribution calculated successfully.');
                    } else {
                        this.showErrorMessage(data.message || 'Failed to calculate mandays.');
                    }
                })
                .catch(error => {
                    console.error('Error calculating mandays:', error);
                    this.showErrorMessage('Error calculating mandays: ' + error.message);
                });
        },

        /**
         * Apply calculated mandays to the B019 form
         */
        applyCalculatedMandays: function(calculationData) {
            if (!calculationData.man_day_distribution) {
                console.warn('No man_day_distribution in calculation data');
                return;
            }

            const distribution = calculationData.man_day_distribution;
            const breakdownRows = calculationData.breakdown_rows || [];

            // Fill the main man-day distribution fields
            this.fillDistributionFields(distribution);

            // Fill or display breakdown rows
            this.populateBreakdownTable(breakdownRows);

            // Update hidden JSON fields if they exist
            this.updateHiddenJsonFields(distribution, breakdownRows);

            // Let page-level logic apply SA/REA/PRA/RA ratio on visible fields.
            if (typeof window.setBaseDistribution === 'function') {
                window.setBaseDistribution(distribution);
            }
            if (typeof window.applyAuditDistribution === 'function') {
                window.applyAuditDistribution();
            }
        },

        /**
         * Fill individual scheme distribution fields
         */
        fillDistributionFields: function(distribution) {
            const schemeMap = {
                'qms': 'md_qms',
                'ems': 'md_ems',
                'ohsms': 'md_ohsms',
                'enms': 'md_enms',
                'fsms': 'md_fsms',
                'haccp': 'md_haccp',
                'mdqms': 'md_mdqms',
                'isms': 'md_isms',
                'itsms': 'md_itsms',
                'bcms': 'md_bcms',
                'tpi': 'md_tpi',
                'fssai': 'md_fssai',
            };

            for (const [schemeKey, fieldId] of Object.entries(schemeMap)) {
                const inputElement = document.getElementById(fieldId);
                if (inputElement && distribution[schemeKey] !== null && distribution[schemeKey] !== undefined) {
                    inputElement.value = distribution[schemeKey];
                    inputElement.dispatchEvent(new Event('change', { bubbles: true }));
                }
            }

            // Fill total field
            const totalElement = document.getElementById('md_total');
            if (totalElement && distribution.total !== null && distribution.total !== undefined) {
                totalElement.value = distribution.total;
                totalElement.dispatchEvent(new Event('change', { bubbles: true }));
            }
        },

        /**
         * Populate breakdown table with calculated values
         */
        populateBreakdownTable: function(breakdownRows) {
            const tableBodySelector = '#mandayBreakdownTableBody, .manday-breakdown-body, [data-manday-breakdown]';
            const tableBody = document.querySelector(tableBodySelector);

            if (!tableBody) {
                console.warn('Breakdown table not found');
                return;
            }

            // Clear existing rows (except header)
            const existingRows = tableBody.querySelectorAll('tr[data-scheme-key]');
            existingRows.forEach(row => row.remove());

            // Add new rows from calculation
            breakdownRows.forEach(row => {
                this.addOrUpdateBreakdownRow(tableBody, row);
            });
        },

        /**
         * Add or update a breakdown row in the table
         */
        addOrUpdateBreakdownRow: function(tableBody, rowData) {
            const schemeKey = rowData.scheme_key;
            let existingRow = tableBody.querySelector(`tr[data-scheme-key="${schemeKey}"]`);

            const rowHTML = `
                <tr data-scheme-key="${schemeKey}">
                    <td>${this.escapeHtml(rowData.scheme)}</td>
                    <td class="text-right">${rowData.base_value}</td>
                    <td><input type="number" step="0.01" value="${rowData.sa1 || 0}" class="form-control form-control-sm manday-input" data-type="sa1" data-scheme="${schemeKey}"></td>
                    <td><input type="number" step="0.01" value="${rowData.sa2 || 0}" class="form-control form-control-sm manday-input" data-type="sa2" data-scheme="${schemeKey}"></td>
                    <td><input type="number" step="0.01" value="${rowData.rea || 0}" class="form-control form-control-sm manday-input" data-type="rea" data-scheme="${schemeKey}"></td>
                    <td><input type="number" step="0.01" value="${rowData.pra || 0}" class="form-control form-control-sm manday-input" data-type="pra" data-scheme="${schemeKey}"></td>
                    <td><input type="number" step="0.01" value="${rowData.ra || 0}" class="form-control form-control-sm manday-input" data-type="ra" data-scheme="${schemeKey}"></td>
                </tr>
            `;

            if (existingRow) {
                existingRow.innerHTML = rowHTML.match(/<td.*?<\/td>/gs).join('');
            } else {
                const newRow = document.createElement('tr');
                newRow.setAttribute('data-scheme-key', schemeKey);
                newRow.innerHTML = rowHTML.match(/<td.*?<\/td>/gs).join('');
                tableBody.appendChild(newRow);
            }
        },

        /**
         * Update hidden JSON fields if they exist
         */
        updateHiddenJsonFields: function(distribution, breakdownRows) {
            // Update man_day_distribution_json if it exists
            const mandayJsonField = document.querySelector('input[name="man_day_distribution_json"], textarea[name="man_day_distribution_json"]');
            if (mandayJsonField) {
                mandayJsonField.value = JSON.stringify(distribution);
                mandayJsonField.dispatchEvent(new Event('change', { bubbles: true }));
            }

            // Update breakdown JSON if it exists
            const breakdownJsonField = document.querySelector('input[name="manday_breakdown_json"], textarea[name="manday_breakdown_json"]');
            if (breakdownJsonField) {
                const breakdownData = {
                    rows: breakdownRows,
                    generated_at: new Date().toISOString(),
                };
                breakdownJsonField.value = JSON.stringify(breakdownData);
                breakdownJsonField.dispatchEvent(new Event('change', { bubbles: true }));
            }
        },

        /**
         * Calculate and update totals when individual fields change
         */
        recalculateTotals: function() {
            const schemeFields = document.querySelectorAll('[data-scheme-input]');
            let total = 0;

            schemeFields.forEach(field => {
                const value = parseFloat(field.value) || 0;
                total += value;
            });

            const totalField = document.getElementById('md_total');
            if (totalField) {
                totalField.value = this.roundDecimal(total, 2);
                totalField.dispatchEvent(new Event('change', { bubbles: true }));
            }
        },

        /**
         * Round decimal to specified places
         */
        roundDecimal: function(value, places = 2) {
            const factor = Math.pow(10, places);
            return Math.round(value * factor) / factor;
        },

        /**
         * Escape HTML special characters
         */
        escapeHtml: function(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        },

        /**
         * Show success message to user
         */
        showSuccessMessage: function(message) {
            this.showMessage(message, 'success');
        },

        /**
         * Show error message to user
         */
        showErrorMessage: function(message) {
            this.showMessage(message, 'danger');
        },

        /**
         * Show generic message
         */
        showMessage: function(message, type = 'info') {
            const alertClass = `alert alert-${type}`;
            const alertElement = document.createElement('div');
            alertElement.className = `${alertClass} alert-dismissible fade show`;
            alertElement.setAttribute('role', 'alert');
            alertElement.innerHTML = `
                ${message}
                <button type="button" class="close" data-dismiss="alert" aria-label="Close">
                    <span aria-hidden="true">&times;</span>
                </button>
            `;

            const formContainer = document.querySelector('.container-fluid') || document.body;
            formContainer.insertBefore(alertElement, formContainer.firstChild);

            setTimeout(() => {
                alertElement.remove();
            }, 5000);
        },
    };

    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => {
            B019MandayCalculator.init();
        });
    } else {
        B019MandayCalculator.init();
    }

    // Export to global scope
    window.B019MandayCalculator = B019MandayCalculator;
})();
