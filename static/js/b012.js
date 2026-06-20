    function openNav() {
      document.getElementById("mySidenav").style.width = "315px";
    }
    
    function closeNav() {
      document.getElementById("mySidenav").style.width = "0";
    }

    function lostReason(val)
    {
      if(val == "Other")
      {
        $("#lost_reason_div").show();
      }
      else{
        $("#lost_reason_div").hide();
      }
    }
    function amount(res,field) {
      let paid,total;
      if(field=="paid")
      {
        paid = parseFloat(res);
        total = parseFloat($("#total").val());
      }
      else{
        total = parseFloat(res);
        paid = parseFloat(($("#paid").val() != '')?$("#paid").val():0);
      }
  
      if (paid > total) {
          $("#amountMsg").css("display", "block");
          $("#amountMsg").html("Total amount can't be greater than the paid amount");
      } else {
          $("#amountMsg").css("display", "none");
          let unpaid = total - paid;
          $("#unpaid").val(unpaid.toFixed(2)); // Set the unpaid amount and round to 2 decimal places
      }
    }
  
    function userCheck(value)
    {
      var msg = $("#ajax_msg");
      if(value.length < 5)
      {
        msg.html("Minimum length : 5");
        msg.css({'color':'red'});
      }
      else{
          var csrf_token = $('[name="csrfmiddlewaretoken"]').val();
          $.ajax({
            url: "/usernameCheck/",
            method:"POST",
            headers: {"X-CSRFToken": csrf_token},
            data:{data:value , csrfmiddlewaretoken: csrf_token},
            success: function(res){
              if(!res.success){
                msg.html(res.message);
                msg.css({'color':'red'});
              }
              else{
                msg.html('');
              }
          }});
      }
    }

    function team(value)
    {
      if(value == "manageMember")
      {
        $("#team").show();
        $("#team_edit").show();
      }
      else{
        $("#team").hide();
        $("#team_edit").hide();
      }
    }

    var $table = $('#table')
    var $remove = $('#remove')
    var selections = []
    // filters search
    var currentStatus = ''; // Initialize with an empty string
    var queryObject = {};
    function changeStatusButton(newStatus,queryName,def=null) 
    {
      currentStatus = newStatus;
      if (def == "date") {
        if (queryName == "end" && queryObject["start"]) {
            queryObject[queryName] = currentStatus;
            queryObject["start"] = queryObject["start"];
        } else if (queryName == "start" && !queryObject["end"]) {
            queryObject["end"] = new Date().toISOString().split('T')[0];
            queryObject[queryName] = currentStatus;
        } else {
            queryObject[queryName] = currentStatus;
        }
      } else {
        queryObject[queryName] = currentStatus;
      }
        $('#table').bootstrapTable('refresh', {
            query: queryObject
        });
    }
    function queryParams(params) {
    return {
        ...params, // Include default pagination and sorting params
        start: document.querySelector('#mySidenav input[name="start"]').value || '',
        end: document.querySelector('#mySidenav input[name="end"]').value || '',
        standard: document.querySelector('#mySidenav select[name="standard"]').value || '',
        country: document.querySelector('#mySidenav select[name="country"]').value || '',
        assignedBy: document.querySelector('#mySidenav select[name="assignedBy"]').value || '',
        assignedTo: document.querySelector('#mySidenav select[name="assignedTo"]').value || '',
        workingStatus: document.querySelector('#mySidenav select[name="workingStatus"]').value || ''
    };
}
    function getIdSelections() {
      return $.map($table.bootstrapTable('getSelections'), function (row) {
        return row.id
      })
    }
    function responseHandler(res) {
      console.log("Full Data from Server:", res);
      $.each(res.rows, function (i, row) {
        row.state = $.inArray(row.id, selections) !== -1
      })
      return res
    }
  
    function detailFormatter(index, row) {
      var html = []
      $.each(row, function (key, value) {
        html.push('<p><b>' + key + ':</b> ' + value + '</p>')
      })
      return html.join('')
    }
    function deleteFun() {
      let delete_reason = $('[name="delete_reason"]').val();
      let delete_id = $('[name="delete_id"]').val();
      var csrf_token = $('[name="csrfmiddlewaretoken"]').val();
      $.ajax({
          url: '/delete_lead/',  
          method: 'POST',
          data: {
              "id": delete_id,
              "reason": delete_reason
          },
          headers: {"X-CSRFToken": csrf_token},
          success: function (response) {
              $("#delete").modal("hide");
              if (response.success) {
                  $table.bootstrapTable('remove', {
                      field: 'id',
                      values: [response.id]
                  });
                  snackbar("Successfully Deleted");
              } else {
                  snackbar('Failed to delete.');
              }
          },
          error: function () {
              console.log('Failed to delete row. Please try again later.');
          }
      });
  }
  function editPayment(date,amount,index)
  {
    $('[name="index"]').val(index);
    $('[name="paid"]').val(amount);
    $('[name="date"]').val(date);
  }
  function formReset(){
    $('[name="index"]').val('');
    $('[name="paid"]').val('');
    $('[name="date"]').val('');
  }
    function lostFun() {
      $('#loading').html(`<img class="b012-loading-gif" src="${(window.B012_CONFIG || {}).loadingGifUrl || ''}">`);
      $("#lost").modal("hide");
      let lost_reason = $('[name="lost_reason"]').val();
      let lost_id = $('[name="lost_id"]').val();
      let lost_reason_desc = $('[name="lost_reason_desc"]').val();
      var csrf_token = $('[name="csrfmiddlewaretoken"]').val();
      $.ajax({
          url: '/lost_lead/',  
          method: 'POST',
          data: {
              "id": lost_id,
              "reason": lost_reason,
              "other": lost_reason_desc
          },
          headers: {"X-CSRFToken": csrf_token},
          success: function (response) {
              $('#loading').html(``);
              if (response.success) {
                  snackbar("Successfully Updated");
              } else {
                  snackbar('Failed to Update.');
              }
          },
          error: function () {
              $('#loading').html(``);
              snackbar('Missing details');
          }
      });
  }
  function cpnFun()
  {
    let cpnOption = $('[name="cpnOption"]:checked').val();
    let cpn_id = $('[name="cpn_id"]').val();
    var csrf_token = $('[name="csrfmiddlewaretoken"]').val();
    console.log(cpnOption);
    $.ajax({
          url: '/cpnGenerate/',  
          method: 'POST',
          data: {
              "id": cpn_id,
              "cpnOption": cpnOption
          },
          headers: {"X-CSRFToken": csrf_token},
          success: function (response) {
              $('#loading').html(``);
              $("#cpn").modal("hide");
              if (response.success) {
                  snackbar("Successfully Updated");
              } else {
                  snackbar(response.msg);
              }
          },
          error: function () {
              $('#loading').html(``);
              snackbar('Missing details');
          }
      });
  }  
  function StatusChange(value,id,enquiry) 
    {
      if (value == 4)
      {
        $('[name="lost_id"]').val(id);
        $("#lost").modal("show");
      }
      else if (value == 2 && enquiry == 'Certification')
      {
        $('[name="cpn_id"]').val(id);
        $("#cpn").modal("show");
      }
      else
      {
        var csrf_token = $('[name="csrfmiddlewaretoken"]').val();
        $.ajax({
          url: '/leadStatus/', 
          headers: {"X-CSRFToken": csrf_token},
          method:"POST",
          data:{
            "id":id,
            "val":value
          },
          success: function (response) {
            if (response.success) {
              snackbar("Status Updated Successfully");
            }
          },
          error: function () {
            console.log('Failed to delete row. Please try again later.');
          }
        });
      }
    }
    function paymentUpdate(id,market_form)
    {
      $('#loading').html(`<img class="b012-loading-gif" src="${(window.B012_CONFIG || {}).loadingGifUrl || ''}">`);
      var csrf_token = $('[name="csrfmiddlewaretoken"]').val();
      $.ajax({
        url: '/paymentDetail/?id='+id, 
        headers: {"X-CSRFToken": csrf_token},
        success: function (response) {
          $('#loading').html(``);
          if (response.success) {
            $.each(response.data, function(key, value) {
              // Find the input field with the corresponding name and set its value
              $('[name="' + key + '"]').val(value);
            });
            if(market_form == 'MSB' || market_form == 'RA'|| market_form == 'Satellite Office')
            {
              $('[name=date]').prop('disabled', true);
              $('[name=paid]').prop('disabled', true);
              $('[name=paymentSubmit]').prop('disabled', true);
              $('[name=paymentSubmit]').css('cursor', 'not-allowed');
            }
            $('#paidRecord').html('');
            console.log(response.data.record);
            if(Object.keys(response.data.record).length !== 0)
            {
              let record = `<label for="message-text" class="col-form-label">Payment Record:</label>
              <table class="table table-bordered">
                <thead>
                  <tr>
                    <th scope="col">Record Date</th>
                    <th scope="col">Amount</th>
                    <th scope="col">Screenshot</th>
                    <th>Edit</th>
                  </tr>
                </thead>
                <tbody>
              `;
              $.each(response.data.record, function(index,item) {
                // Find the input field with the corresponding name and set its value
                record += ` <tr>
                              <td scope="col">${item['date']}</td>
                              <td scope="col">${item['amount']}</td>
                              <td scope="col"><a href="/media/${item['screenshot']}" target="_blank" class="${(item['screenshot'] == '')?`disabled`:``}">View</a></td>
                              <td><a onclick="editPayment('${item['date']}',${item['amount']},${index})" ><i class="ri-edit-2-line"></i></a></td>
                            </tr>` ;
              });
              record += `</tbody></table>`
              $('#paidRecord').html(record);
            }
            $("#payment").modal("show");
            //snackbar("Status Updated Successfully");
            console.log(response.data);
          }
        },
        error: function () {
          console.log('Failed to delete row. Please try again later.');
        }
      });
    }
    function DetailsFormatter(value, row, index) {
      return [
        '<div><b>Name: </b>'+row.first_name + ' '+ (row.last_name?row.last_name:'')+'</div>',
        '<div><b>Contact: </b>'+row.phone+'</div>',
        '<div><b>E-Mail: </b>'+row.email+'</div>',
      ].join('')
    }
    function StatusFormatter(value, row, index) {
        let selectedText = "";
        let options = [
            { value: "2", text: "Won" },
            { value: "3", text: "Postpone" },
            { value: "4", text: "Lost" }
        ];
        // Direct market ke liye "Assigned" bhi available hoga
        if (row.market_form == "Direct" || row.market_form == "Corporate") {
            options.unshift({ value: "1", text: "Assigned" });
        }
      
        let selectOptions = ['<option selected disabled>--Status--</option>'];
      
        options.forEach(option => {
            let isSelected = row.status == option.value ? " selected" : "";
            selectOptions.push(`<option value="${option.value}"${isSelected}>${option.text}</option>`);
        
            // Get selected option text
            if (row.status == option.value) {
                selectedText = option.text;
            }
        });
        return {
            display: `<select class="selectClass" onchange="StatusChange(this.value, ${row.id})">${selectOptions.join('')}</select>`,
            export: selectedText
        };
    }
  
    window.operatestatus = {
      'click .like': function (e, value, row, index) {
        var id= row.id;
        var csrf_token = $('[name="csrfmiddlewaretoken"]').val();
        $.ajax({
          url: '/edit_manage_team/?id=' + id,  // Replace '/deleteRow/' with your actual delete endpoint
          headers: {"X-CSRFToken": csrf_token},
          success: function (response) {
            // Assuming response.success is true if the deletion is successful
            //console.log(response)
            if (response.success) {
              //console.log(response.data);
              $.each(response.data, function(key, value) {
                // Find the input field with the corresponding name and set its value
                $('[name="' + key + '"]').val(value);
            });
            if(response.data['edit_type'] == "manageTL")
            {
              $("#team_edit").hide();
            }
            else if(response.data['edit_type'] == "manageMember")
            {
              $("#team_edit").show();

            }
              $("#edit").modal("show");
            } else {
              console.log('Failed to delete row.');
            }
          },
          error: function () {
            console.log('Failed to delete row. Please try again later.');
          }
        });
      },
      'click .remove': function (e, value, row, index) {
        var id= row.id;
        var csrf_token = $('[name="csrfmiddlewaretoken"]').val();
        var ans = confirm("Do you really want to delete?");
        if (ans == true){
          console.log("hi");
            $.ajax({
              //url: '/delete_team/' + id,  // Replace '/deleteRow/' with your actual delete endpoint
              url: '/delete_manage_team/?id=' + id,  // Replace '/deleteRow/' with your actual delete endpoint
              type: 'DELETE',
              headers: {"X-CSRFToken": csrf_token},
              success: function (response) {
                // Assuming response.success is true if the deletion is successful
                if (response.success) {
                    $table.bootstrapTable('remove', {
                        field: 'id',
                        values: [id]
                    });
                } else {
                  console.log('Failed to delete row.');
                }
              },
              error: function () {
                console.log('Failed to delete row. Please try again later.');
              }
            });
        }
      }
    }
    function operateFormatter(value, row, index) {
      var userType = (window.B012_CONFIG || {}).userType || '';
      if (userType === 'Team') {
        return [
          '<div class="b012-actions">',
            '<a class="like b012-action-btn" href="javascript:void(0)" aria-label="Edit">',
            '<i class="ri-edit-line"></i>',
            '</a>',
          '<a class="create-b019 b012-action-btn" href="javascript:void(0)" aria-label="Create B019">',
          '<i class="ri-file-copy-line"></i>',
          '</a>',
          '</div>'
        ].join('');
    } else {
        return [
          '<div class="b012-actions">',
            '<a class="like b012-action-btn" href="javascript:void(0)" aria-label="Edit">',
            '<i class="ri-edit-line"></i>',
            '</a>',
          '<a class="create-b019 b012-action-btn" href="javascript:void(0)" aria-label="Create B019">',
          '<i class="ri-file-copy-line"></i>',
          '</a>',
            '<a class="remove b012-action-btn is-delete" href="javascript:void(0)" aria-label="Delete">',
            '<i class="ri-delete-bin-5-line"></i>',
            '</a>',
          '</div>'
        ].join('');
    }
    }
  
    window.operateEvents = {
      'click .like': function (e, value, row, index) {
        window.location.href = "/addB012/?id="+row.id;
      },
      'click .create-b019': function (e, value, row, index) {
        window.location.href = "/b019/add/?b012_id=" + row.id;
      },
      'click .remove': function (e, value, row, index) {
        var id= row.id;
        $('[name="delete_reason"]').val('');
        $('[name="delete_id"]').val(row.id);
        $("#delete").modal("show");
      }
    }
  
    function totalTextFormatter(data) {
      return 'Total'
    }
  
    function totalNameFormatter(data) {
      return data.length
    }
  
    function totalPriceFormatter(data) {
      var field = this.field
      return '$' + data.map(function (row) {
        return +row[field].substring(1)
      }).reduce(function (sum, i) {
        return sum + i
      }, 0)
    }
  
    function initTable() {
  $table.bootstrapTable('destroy').bootstrapTable({
    locale: $('#locale').val(),

    columns: [
      {
        title: 'S No.',
        field: 'sno',
        align: 'center',
        valign: 'middle',
      },
      {
        title: 'Temporary Number',
        field: 'temp_number',
        valign: 'middle',
      },
      {
        title: 'Lead Name',
        field: 'lead_name',
        valign: 'middle',
      },
      {
        title: 'Company Name',
        field: 'company_name',
        valign: 'middle',
      },
      {
        title: 'Location',
        field: 'location',
        valign: 'middle',
      },
      {
        title: 'Standard Type',
        field: 'std_type',
        valign: 'middle',
        align: 'center'
      },
      {
        title: 'Standard Name',
        field: 'standard',
        align: 'center',
        valign: 'middle'
      },
      {
        title: 'Acknowledge Status',
        field: 'acknowledge',
        align: 'center',
        valign: 'middle',
        formatter: function(value, row) {
          const text = String(value || '').trim().toLowerCase();
          if (!text) return '-';

          const statusMap = {
            0: 'Pending',
            1: 'Completed',
            2: 'In Process',
            3: 'In Review'
          };

          const textToCode = {
            pending: 0,
            completed: 1,
            complete: 1,
            done: 1,
            'in process': 2,
            'in-progress': 2,
            progress: 2,
            review: 3,
            'in review': 3
          };

          const code = Number.isFinite(Number(value)) ? Number(value) : textToCode[text];
          const label = statusMap[code] || value || '-';
          const statusClass = {
            0: 'is-pending',
            1: 'is-completed',
            2: 'is-process',
            3: 'is-review'
          };

          return `<span class="b012-status ${statusClass[code] || ''}">${label}</span>`;
        }
      },
      {
        title: 'Generated By',
        field: 'enteredBy',
        align: 'center',
        valign: 'middle'
      },
      {
        title: 'Insert Date',
        field: 'created_at',
        align: 'center',
        valign: 'middle',
        sortable: true
      },
      {
        field: 'operate',
        title: 'Action',
        align: 'center',
        clickToSelect: false,
        events: window.operateEvents,
        formatter: operateFormatter
      }
    ],

    showExport: false
  });
  const $b012Search = $('.b012-table-shell .fixed-table-toolbar .search');
  const $b012SearchInput = $b012Search.find('input').attr(
    'placeholder',
    'Search by temporary no., lead, company, or standard'
  );
  if (!$b012Search.find('.b012-search-btn').length) {
    $('<button type="button" class="btn b012-search-btn"><i class="ri-search-line"></i> Search</button>')
      .on('click', function () {
        $table.bootstrapTable('resetSearch', $b012SearchInput.val().trim());
      })
      .appendTo($b012Search);
  }

  $table.on(
    'check.bs.table uncheck.bs.table check-all.bs.table uncheck-all.bs.table',
    function () {
      $remove.prop('disabled', !$table.bootstrapTable('getSelections').length);
      selections = getIdSelections();
    }
  );

  $table.on('all.bs.table', function (e, name, args) { });

  $remove.click(function () {
    var ids = getIdSelections();
    $table.bootstrapTable('remove', {
      field: 'id',
      values: ids
    });
    $remove.prop('disabled', true);
  });
}

if ($table.length && $.fn.bootstrapTable) {
  initTable();

  $table.css('height', '65%');

  $(document).ready(function() {
    var $table = $('#table');
    var columnWidths = ['auto', 'auto', 'auto', 'auto', 'auto', 'auto', 'auto'];

    $table.find('thead th').each(function(index) {
      $(this).css('width', columnWidths[index]);
    });
  });
}

if ((window.B012_CONFIG || {}).page === 'add') {
/* B012 add page scripts extracted from templates/pages/marketing/B012/addB012.html. */
(function () {
    "use strict";

    // ----------------------------------------------------------------
    // CONSTANTS & STATIC DATA
    // ----------------------------------------------------------------

    /** Safely parse Django JSON template variables */
    const allLeads = (window.B012_CONFIG && window.B012_CONFIG.leadsWithB001c) || [];
    const providers = (window.B012_CONFIG && window.B012_CONFIG.providers) || [];
    const B012_LEAD_CONTEXT_URL = (window.B012_CONFIG && window.B012_CONFIG.leadContextUrl) || '';
    const leadContextCache = {};
    allLeads.forEach(function (lead) {
      if (lead && lead.lead_id && lead.standards) {
        leadContextCache[String(lead.lead_id)] = lead;
      }
    });

    const PAST_PERF_ROWS = [
      "Need of conducting Stage-1 before REA ( In Case there is any significant changes in the management system, <br>the organisation or the context of the organisation )",
      "A Summary of review of previous audit reports/NCRs analysis",
      "BSCIC Management w.r.t Complaints/Feedback from the Organisation Towards BSCIC or its people",
      "Any previous Invoicing Issues",
      "Summary of Timely Audits within the Certification Cycle",
      "Confirm Suitability of Present Scope of Registration",
      "In case if a major NCR is identified during REA, the organization has sufficient time to implement <br> and complete CA prior to expiry"
    ];

    const FOOD_PAST_PERF_ROWS = [
      "Need of conducting Stage-1 before REA<br>(In case if there is any significant changes in the<br>management system, the organization, or the context of<br>the organization)",
      "A summary of review of previous Audit reports and NCRs<br>analysis",
      "BSCIC Management w.r.t. Complaints or Feedback from<br>the Organization towards BSCIC or its people",
      "Any previous Invoicing Issues",
      "Summary of Timely Audits within the Certification Cycle",
      "Confirm Suitability of Present Scope of Registration",
      "In case if a major NCR is identified during REA, the<br>organization has sufficient time to implement<br>and complete CA prior to expiry"
    ];

    const MDR_APPENDIX_C_ROWS = [
      'List of Medical Device as Per Medical Device Rules 2017',
      'Generic Name / Brand Name / Grouping Category / Notified Category / Class of Device',
      'Sterilization / Shelf Life / Intended Use / Device Master File',
      'NOTE: If products are already CE marked, please send copy of the EC Certificate for reference'
    ];

    const REMOTE_JUST_ROWS = [
      "Travel to Client specific location not reasonable",
      "Unavoidable changes in scheduling for the Auditor",
      "Limited timeframe",
      "Client has systematic implementation of its MS & prown track record of conformance at location",
      "Minor extension to registered scope",
      "Proven track record of conformance at the location",
      "Low risk level of audit",
      "On-site audit could not be completed",
      "Follow up audit scheduled due to major NC",
      "Visit is not achievable within a short time frame",
      "Audit team already familiar with the MS",
      "Virtual office or flexi office in economic zones/Offshore offices",
      "There is an extraordinary event or circumstance",
      "Any other reason other than the above"
    ];

    const RECOM_CR_PANEL = [
      "CR Panel Recommends Full Remote Audit",
      "CR Panel Recommends Combination of Remote + Onsite Audit (50%-50%)",
      "CR Panel Recommends Full Onsite Audit",
    ];

    const IAF_DATA = {
      QMS: [
        { max: 5, days: 1.5 }, { max: 10, days: 2 }, { max: 15, days: 2.5 }, { max: 25, days: 3 },
        { max: 45, days: 4 }, { max: 65, days: 5 }, { max: 85, days: 6 }, { max: 125, days: 7 }
      ],
      EMS: [
        { max: 5, High: 3, Med: 2.5, Low: 2.5, Lim: 2.5 },
        { max: 10, High: 3.5, Med: 3, Low: 3, Lim: 3 },
        { max: 15, High: 4.5, Med: 3.5, Low: 3, Lim: 3 },
        { max: 25, High: 5.5, Med: 4.5, Low: 3.5, Lim: 3 },
        { max: 45, High: 7, Med: 5.5, Low: 4, Lim: 3 },
        { max: 65, High: 8, Med: 6, Low: 4.5, Lim: 3.5 }
      ],
      OHSMS: [
        { max: 5, High: 3, Med: 2.5, Low: 2.5 },
        { max: 10, High: 3.5, Med: 3, Low: 3 },
        { max: 15, High: 4.5, Med: 3.5, Low: 3 },
        { max: 25, High: 5.5, Med: 4.5, Low: 3.5 },
        { max: 45, High: 7, Med: 5.5, Low: 4 },
        { max: 65, High: 8, Med: 6, Low: 4.5 }
      ]
    };

    const PERSONNEL_MASTER = [
      { label: "Office Staff: (100%)(Management/Admin/ HR/Office Staff)", key: "Mgmt/Admin" },
      { label: "Industrial Staff: (100%) Production/ Service Provision/ QA", key: "Production/QA" },
      { label: "Design Staff (100%)", key: "Design" },
      { label: "Driver (25%) (applicable for QMS scheme only)", key: "Driver(S)" },
      { label: "Unskilled workers/ Helper (25%) [limited to office area]", key: "Unskilled" },
      { label: "Temporaries/ Casuals/ Trainees (10%)[limited to office area]", key: ["Temps", "Casuals", "Trainees"] },
      { label: "Part Time Employees (50%)", key: "Contractual" },
      { label: "Energy Management Team (100%)", key: "EnTeam" },
      { label: "Person responsible for the major changes affecting energy performance (100%)", key: "EnMajor" },
      { label: "Person responsible for the effectiveness of the EnMS (100%)", key: "EnEffect" },
      { label: "Person responsible for significant energy uses (100%)", key: "EnSignif" },
      { label: "Person responsible for developing, implementing or maintaining energy <br> performance improvements including objectives, targets & action plans (100%)",
          key: "EnDev"
      }
    ];

    const FOOD_PERSONNEL_MASTER = [
      { label: "Office Staff: (100%) (Management/ Admin/ HR/Office Staff)", key: "Mgmt/Admin", factor: 1 },
      { label: "Industrial Staff: (100%) Production/ Service Provision/ QA", key: "Production/QA", factor: 1 },
      { label: "Contractual Technical Employees (100%)", key: ["Contractual", "Contractual(s)", "Contractual Technical Employees"], factor: 1 },
      { label: "Unskilled workers (25%)", key: "Unskilled", factor: 0.25 },
      { label: "Temporaries/ Casuals/ Trainees (10%)", key: ["Temps", "Temporaries", "Casuals", "Trainees"], factor: 0.10 },
      { label: "Part Time Employees (50%)", key: ["Part Time", "PartTime", "Part-time", "Part time"], factor: 0.50 }
    ];

    const MDQMS_PERSONNEL_MASTER = [
      { label: "Office Staff: (100%)(Management/Admin/ HR/Office Staff)", key: "Mgmt/Admin", factor: 1 },
      { label: "Industrial Staff: (100%) Production/ Service Provision/ QA", key: "Production/QA", factor: 1 },
      { label: "Design Staff (100%)", key: "Design", factor: 1 },
      { label: "Driver (25%)", key: "Driver(S)", factor: 0.25 },
      { label: "Unskilled workers (25%)", key: "Unskilled", factor: 0.25 },
      { label: "Temporaries/ Casuals/ Trainees (10%)", key: ["Temps", "Temporaries", "Casuals", "Trainees"], factor: 0.10 },
      { label: "Part Time Employees (50%)", key: ["Part Time", "PartTime", "Part-time", "Part time"], factor: 0.50 }
    ];

    const FOOD_STANDARD_PATTERNS = ['FSMS', 'HACCP', 'FSSC', 'ISO 22000', '22000', '22003', 'FOOD'];
    const MDQMS_STANDARD_PATTERNS = ['MDQMS', 'MD-QMS', 'MDQMS_MDR', 'ISO 13485', '13485', 'MEDICAL DEVICE', 'MEDICAL DEVICES'];
    const MDR_STANDARD_PATTERNS = ['MDR', 'MDQMS_MDR', 'MEDICAL DEVICE', 'MEDICAL DEVICES'];
    const MDR_STANDARD_REGULATION = 'MDR 2017 G.S.R 78';
    const IT_BCMS_STANDARD_PATTERNS = ['BCMS', 'ISO 22301', '22301', 'BUSINESS CONTINUITY'];
    const IT_ISMS_STANDARD_PATTERNS = ['ISMS', 'ISO/IEC 27001', 'ISO 27001', '27001', 'INFORMATION SECURITY'];
    const IT_PIMS_STANDARD_PATTERNS = ['PIMS', 'ISO/IEC 27701', 'ISO 27701', '27701', 'PRIVACY INFORMATION'];
    const IT_STANDARD_PATTERNS = IT_BCMS_STANDARD_PATTERNS.concat(IT_ISMS_STANDARD_PATTERNS, IT_PIMS_STANDARD_PATTERNS, ['IT-SMS', 'IT_SMS', 'ISO 20000', '20000', 'SERVICE MANAGEMENT']);
    const FOOD_JUSTIFICATION_KEYS = ['fsms', 'haccp', 'fssc'];
    const MDQMS_JUSTIFICATION_KEYS = ['mdqms'];
    const QEO_JUSTIFICATION_KEYS = ['qms', 'ems', 'ohsms', 'enms'];
    const JUSTIFICATION_KEY_LABELS = {
      qms: 'QMS',
      ems: 'EMS',
      ohsms: 'OHSMS',
      enms: 'EnMS',
      mdqms: 'MD',
      fsms: 'FSMS',
      haccp: 'HACCP',
      fssc: 'FSSC'
    };
    const FOOD_REDUCTION_ROWS = [
      'In case of high repetitive shifts or process (Up to 15%)',
      'When the maturity and effectiveness of the FSMS (Up to 10%)',
      'Level of Integration (Up to 15%)',
      'For the level of centralized control of the FSMS (Up to 15%)',
      'High level of automation, closed production systems,<br>use of technology, mechanization and labour intensiveness (Up to 10%)'
    ];
    const FOOD_INCREASE_ROWS = [
      'Temporary Site/Off-site/Head Office Visit (Depends on No. of Sites)',
      'Outsourced Process (10%-20%)',
      'High Complexity (Up to 15%)',
      'Time needed for audit preparation (Up to 10%)',
      'For reporting and, if applicable, conducting post-audit activities (Up to 10%)',
      'For the hazards associated with the products, processes and services<br>of the organization (Up to 20%)',
      'If additional meetings are necessary (Up to 10%)',
      'Time needed to ensure effective remote auditing or use of information<br>and communication technology (ICT) (Up to 15%)',
      'Need for translator (Up to 20%)'
    ];
    const IT_BCMS_INCREASE_ROWS = [
      'Staff speaking in more than one language (requiring interpreter) (up to 10%)',
      'Temporary Site Visit (Depends on No. of Sites)',
      'High degree of legal and regulatory requirements (up to 20%)',
      'A high level of reliance on other parties, such as suppliers (up to 10%)',
      'Complicated logistics involving multi-jurisdiction, multi-site working, in the same, or across several time zone(s) (up to 10%)',
      'Difference activities done in different shifts (up to 10%)',
      'Complex business processes performed within the scope (up to 10%)'
    ];
    const IT_ISMS_REDUCTION_ROWS = [
      'No Design Responsibility (Up to 25%)',
      'Very Small Site (Up to 20%)',
      'Maturity of Mgt. System (Up to 10%)',
      'Prior Knowledge of Org. (Up to 15%)',
      'Client Preparedness (Up to 10%)',
      'High Level of Automation (Up to 10%)',
      'More Staff Off Location i.e. Sale/Drivers/Services etc. (Up to 10%)',
      'Low Risk (Only Q-1) (Up to 20%)',
      'Processes Involving Similar/Repetitive Activities or Single General Activities (Up to 20%)'
    ];
    const IT_ISMS_INCREASE_ROWS = [
      'Very Large Site for Number of Personnel',
      'High Complexity',
      'Unique Activity',
      'Large Scope',
      'Site Visit',
      'Outsources Process (10% - 20%)',
      'Identical Activities (Only Low Complexity) (Up to 20%)',
      'More People in Simple Function (Up to 10%)'
    ];
    const MDQMS_REDUCTION_ROWS = [
      'Audit durations performed solely for the certification scope of Distribution or Transportation Services (Up to 50%)',
      'Reduction of the design/or production process since last audit (Up to 20%)',
      'Reduction of the manufacturer product range since last audit (Up to 20%)',
      "Organization's scope does not include manufacturing and is activities such as wholesale, retail, transportation or maintenance of equipment etc. (Up to 20%)"
    ];
    const MDQMS_INCREASE_ROWS = [
      'Large number of ranges and/or complexity of medical devices',
      'Manufacturers using suppliers to supply processes or parts that are critical to the function of the medical device and/or the safety of the user or finished products, including own label products. When the manufacturer cannot provide sufficient evidence for conformity with audit criteria, then additional time may be allowed for each supplier to be audited',
      "Manufacturers who install product on customer's premises",
      'Poor regulatory compliance by the manufacturer',
      'Multiple shifts and number of production lines',
      'When more than one main technical area is required to be audited the audit time shall be increased to address any additional requirements related to the additional main technical area(s)'
    ];
    const MDR_CONTRACT_REVIEW_ROWS = [
      { no: 1, labels: ['Preliminary Questionnaire Filled'] },
      { no: 2, labels: ['Is the Geographic Location within the scope of accreditation'] },
      { no: 3, labels: ['Any change to the proposal sent'] },
      { no: 4, labels: ['If 3 is yes, please write review remarks'] },
      { no: 5, labels: ['Number of Products'] },
      { no: 6, labels: ['Risk Class of Medical Device as per Sugam Portal'] },
      { no: 7, labels: ['Technical Area / Code'] },
      { no: 8, labels: ['Outsource Processes'] },
      { no: 9, labels: ['No of Employees and Shifts'] },
      { no: 10, labels: ['Accreditation Available'] },
      { no: 11, labels: ['Assessors (Internal/External)', 'Technical Expert with Code (Internal/External)'] },
      { no: 12, labels: ['Accepted / Declined', 'Reason for declining', 'Reason communicated to client (Y/N). If<br>Yes, then state mode of communication'] },
      { no: 13, labels: ['Result(s) of any prior audits (if conducted)'] },
      { no: 14, labels: ['Detailed Reduction Against Justifications'] },
      { no: 15, labels: ["Detailed Increased MD's Against Justifications"] },
      { no: 16, labels: ['Offsite Audit Planning and Reporting'] },
      { no: 17, labels: ['Reviewed at H.O. by Name / Date /<br>Technical Area / Code of Reviewer'] },
      { no: 18, labels: ['Independent Verification by Quality'] }
    ];
    const MDR_APPENDIX_B_ROWS = [
      { label: 'Audit objective and criteria', checks: [false, true] },
      { label: 'Site Tour', checks: [false, true] },
      { label: 'Opening/Closing Meeting', checks: [false, true] },
      { label: 'Products/Medical Devices as per MDR 2017', checks: [true, true] },
      { label: 'Working Hours (location wise) (if applicable)', text: ['NA', 'NA'] },
      { label: 'General Shift (G)', checks: [true, true] },
      { label: 'Morning Shift A (if applicable)', text: ['NA', 'NA'] },
      { label: 'Day Shift B (if applicable)', text: ['NA', 'NA'] },
      { label: 'Night Shift C (if applicable)', text: ['NA', 'NA'] },
      { label: 'Review of Documented Information and Readiness of MDR Implementation', checks: [true, false] },
      { label: 'Statutory /Regulatory / Technological /Other Requirements', checks: [true, true] },
      { label: 'Top Management - Management Responsibility', checks: [true, true] },
      { label: 'Risks associated with Medical device', checks: [true, true] },
      { label: 'Medical Device File', checks: [true, true] },
      { label: 'Production', checks: [true, true] },
      { label: 'Quality Control', checks: [true, true] },
      { label: 'Internal Audits', checks: [true, true] },
      { label: 'Labelling, Identification & Traceability Requirements related to the Product', checks: [true, true] },
      { label: 'Complaints Management', checks: [true, true] },
      { label: 'Supplier Management/Purchasing / Storage Warehousing', checks: [true, true] },
      { label: 'Competence/HR/Training Processes', checks: [true, true] },
      { label: 'Management system at temporary sites (if applicable)', text: ['NA', 'NA'] },
      { label: 'Multiple Sites (if applicable)', checks: [true, true] },
      { label: 'Results of previous audits such as findings<br>Review of Closure evidences of Nonconformities / Observations / Opportunities for Further Improvement raised during last visit', type: 'textarea', tall: true }
    ];
    const MDR_APPENDIX_B_NOTES = [
      'This plan may change based on circumstances.',
      'Assessor to place tick in boxes indicating a full plan. This is required to be updated upon each Assessment. Please cutoff in ink if Not Applicable.',
      'Assessor to include temporary sites in this table in consent with client. This is required to be updated upon each Assessment.',
      'Relevant Stage auditor may justify any change in selection or addition in auditing the Functions/Processes/Activities.'
    ];
    const FOOD_REVIEWER_NAME = 'Sudhanshu Singh';
    const QEO_REVIEWER_NAME = 'Shahrukh Parwez';
    const MDQMS_REVIEWER_NAME = 'Amit';
    const FOOD_REFERENCE_ISO_22003 = 'Requirements of ISO 22003-1:2022';
    const FOOD_REFERENCE_FSSC_22000 = 'Requirements of ISO 22003-1:2022 and FSSC 22000';
    const justificationDefaultMarkup = { reduction: null, increase: null };
    const section19DefaultMarkup = { table: null };
    let itBcmsOriginalOrder = null;
    let itIsmsProcessComplexityHome = null;

    // ----------------------------------------------------------------
    // HELPERS
    // ----------------------------------------------------------------

    function normalizePersonName(value) {
      return String(value || '').replace(/\s+/g, ' ').trim();
    }

    function getSelectedTeamMemberNames() {
      return Array.from(document.querySelectorAll('.team-member-chk:checked'))
        .map(cb => normalizePersonName(cb.value))
        .filter(Boolean);
    }

    function normalizeSavedNameList(value) {
      if (!value) return [];
      if (Array.isArray(value)) {
        return value.map(normalizePersonName).filter(Boolean);
      }
      const text = String(value || '').trim();
      if (!text) return [];
      try {
        const parsed = JSON.parse(text);
        if (Array.isArray(parsed)) {
          return parsed.map(normalizePersonName).filter(Boolean);
        }
      } catch (e) {}
      return text.split(',').map(normalizePersonName).filter(Boolean);
    }

    function getSelectedCodeHolderNames() {
      return Array.from(document.querySelectorAll('.code-holder-chk:checked:not(:disabled)'))
        .map(cb => normalizePersonName(cb.value))
        .filter(Boolean);
    }

    function syncCodeHolderControls() {
      const leaderSelect = document.getElementById('review_at_ho_by_name');
      const leaderName = normalizePersonName(leaderSelect?.value);
      const leaderWrapper = document.getElementById('leader-code-holder-wrapper');
      const leaderCodeHolder = document.getElementById('leader_code_holder');

      if (leaderWrapper && leaderCodeHolder) {
        leaderWrapper.classList.toggle('d-none', !leaderName);
        leaderCodeHolder.disabled = !leaderName;
        if (leaderName) {
          if (leaderCodeHolder.dataset.currentValue && leaderCodeHolder.dataset.currentValue !== leaderName) {
            leaderCodeHolder.checked = false;
          }
          leaderCodeHolder.value = leaderName;
          leaderCodeHolder.dataset.currentValue = leaderName;
        } else {
          leaderCodeHolder.checked = false;
          leaderCodeHolder.value = '';
          leaderCodeHolder.dataset.currentValue = '';
        }
      }

      document.querySelectorAll('.member-code-holder-chk').forEach(cb => {
        const memberName = normalizePersonName(cb.dataset.memberValue || cb.value);
        const memberSelected = !!Array.from(document.querySelectorAll('.team-member-chk:checked'))
          .find(memberCb => normalizePersonName(memberCb.value) === memberName);
        cb.disabled = !memberSelected;
        if (!memberSelected) cb.checked = false;
        cb.closest('.member-code-holder-wrap')?.classList.toggle('text-muted', !memberSelected);
      });
    }

    function makeNameSet(names) {
      return new Set((names || []).map(normalizePersonName).filter(Boolean));
    }

    function getSelectPersonName(selectEl) {
      return normalizePersonName(selectEl?.value || '');
    }

    function applySelectRoleAvailability(selectEl, excludedNames) {
      if (!selectEl) return;

      Array.from(selectEl.options).forEach(option => {
        if (!option.value) {
          option.hidden = false;
          option.disabled = false;
          option.style.display = '';
          return;
        }

        const shouldHide = excludedNames.has(normalizePersonName(option.value));
        option.hidden = shouldHide;
        option.disabled = shouldHide;
        option.style.display = shouldHide ? 'none' : '';
      });

      const selectedOption = selectEl.selectedOptions[0];
      if (selectedOption?.disabled) {
        selectEl.value = '';
      }
    }

    function applyTeamMemberAvailability(excludedNames) {
      document.querySelectorAll('.team-member-chk').forEach(cb => {
        const memberName = normalizePersonName(cb.value);
        const shouldHide = excludedNames.has(memberName);
        const row = cb.closest('.team-member-row');
        const codeHolder = row?.querySelector('.member-code-holder-chk');

        if (shouldHide) {
          cb.checked = false;
          if (codeHolder) codeHolder.checked = false;
        }

        cb.disabled = shouldHide;
        if (row) row.style.display = shouldHide ? 'none' : '';
      });
    }

    function syncTeamRoleAvailability() {
      const leaderSelect = document.getElementById('review_at_ho_by_name');
      const expertSelect = document.getElementById('technical_expert_with_code');
      const observerSelect = document.getElementById('auditors_internal_external');

      let leaderName = getSelectPersonName(leaderSelect);
      applyTeamMemberAvailability(makeNameSet([leaderName]));

      let memberNames = getSelectedTeamMemberNames();
      applySelectRoleAvailability(expertSelect, makeNameSet([leaderName, ...memberNames]));

      let expertName = getSelectPersonName(expertSelect);
      applySelectRoleAvailability(observerSelect, makeNameSet([leaderName, ...memberNames, expertName]));

      let observerName = getSelectPersonName(observerSelect);
      applyTeamMemberAvailability(makeNameSet([leaderName, expertName, observerName]));

      memberNames = getSelectedTeamMemberNames();
      applySelectRoleAvailability(leaderSelect, makeNameSet([...memberNames, expertName, observerName]));

      leaderName = getSelectPersonName(leaderSelect);
      applySelectRoleAvailability(expertSelect, makeNameSet([leaderName, ...memberNames, observerName]));

      expertName = getSelectPersonName(expertSelect);
      applySelectRoleAvailability(observerSelect, makeNameSet([leaderName, ...memberNames, expertName]));
    }

    function restoreCodeHolderSelections(codeHolders) {
      const selectedCodeHolders = new Set(normalizeSavedNameList(codeHolders));
      syncCodeHolderControls();
      document.querySelectorAll('.code-holder-chk').forEach(cb => {
        cb.checked = !cb.disabled && selectedCodeHolders.has(normalizePersonName(cb.value));
      });
    }

    window.refreshSelectionDisplay = function() {
      syncTeamRoleAvailability();
      syncCodeHolderControls();

      const leaderSelect = document.getElementById('review_at_ho_by_name');
      const leaderRef = document.getElementById('leader-reference');
      if (leaderRef) {
        leaderRef.innerHTML = '';
        if (leaderSelect && leaderSelect.value) {
          leaderRef.innerHTML = `<span class="badge bg-primary b012-selection-badge">${leaderSelect.value}</span>`;
        }
      }

      const memberCheckboxes = document.querySelectorAll('.team-member-chk:checked');
      const teamMemberRef = document.getElementById('team-member-reference');
      if (teamMemberRef) {
        teamMemberRef.innerHTML = '';
        memberCheckboxes.forEach(cb => {
          teamMemberRef.innerHTML += `<span class="badge bg-secondary b012-selection-badge">${cb.value}</span>`;
        });
      }

      const codeHolderRef = document.getElementById('code-holder-reference');
      if (codeHolderRef) {
        codeHolderRef.innerHTML = '';
        getSelectedCodeHolderNames().forEach(name => {
          codeHolderRef.innerHTML += `<span class="badge bg-warning text-dark b012-selection-badge">Code holder: ${name}</span>`;
        });
      }

      const expertSelect = document.querySelector('[name="technical_expert_with_code"]');
      const expRef = document.getElementById('expert-reference');
      if (expRef) {
        expRef.innerHTML = '';
        if (expertSelect && expertSelect.value) {
          expRef.innerHTML = `<span class="badge bg-info text-dark b012-selection-badge">${expertSelect.value}</span>`;
        }
      }

      const auditorSelect = document.querySelector('[name="auditors_internal_external"]');
      const audRef = document.getElementById('auditor-reference');
      if (audRef) {
        audRef.innerHTML = '';
        if (auditorSelect && auditorSelect.value) {
          audRef.innerHTML = `<span class="badge bg-success b012-selection-badge">${auditorSelect.value}</span>`;
        }
      }
    };

    function getCurrentStandardType() {
      return document.getElementById('standard_type')?.value || 'iso';
    }

    function isFoodSchemeType(stdType) {
      return String(stdType || getCurrentStandardType()).toLowerCase() === 'food';
    }

    function isMDQMSStandardType(stdType) {
      return String(stdType || getCurrentStandardType()).toLowerCase() === 'mdqms';
    }

    function isMDRStandardType(stdType) {
      return String(stdType || getCurrentStandardType()).toLowerCase() === 'mdr';
    }

    function isITStandardType(stdType) {
      const selected = String(stdType || getCurrentStandardType()).toLowerCase();
      return selected === 'it_schemes' || selected === 'it' || selected === 'it_isms' || selected === 'it_pims';
    }

    function isITISMSStandardType(stdType) {
      const selected = String(stdType || getCurrentStandardType()).toLowerCase();
      return selected === 'it_schemes' || selected === 'it_isms' || selected === 'it_pims';
    }

    function isITPIMSStandardType(stdType) {
      const selected = String(stdType || getCurrentStandardType()).toLowerCase();
      return selected === 'it_pims';
    }

    function isITBCMSStandardType(stdType) {
      return String(stdType || getCurrentStandardType()).toLowerCase() === 'it';
    }

    function isITSchemesStandardType(stdType) {
      return String(stdType || getCurrentStandardType()).toLowerCase() === 'it_schemes';
    }

    function getITStandardConfig(stdType) {
      if (String(stdType || getCurrentStandardType()).toLowerCase() === 'it_schemes') {
        return {
          label: 'IT schemes',
          shortLabel: 'IT schemes',
          standardFallback: 'ISMS, IT-SMS, BCMS, PIMS, QMS, AIMS',
          managementSystemLabel: 'MS',
          technicalAreaLabel: 'NACE/ IAF Code/ Technical Area Applicable &',
          mandayBasis: 'Mandays as per Annex B of ISO/IEC 27006 & as per PS 9.1.4 of ISO 27006-2',
          reviewerLabel: 'NACE/IAF Code/ Technical Area/ Category Code of Reviewer',
          businessSectorPlaceholder: 'e.g. IAF 33',
          appendixTitleSuffix: 'TEMPORARY & MULTI SITES ORGANISATION',
          documentedInfoLabel: 'Any significant changes to the MS documented information - Triggering a need of Stage 1 before REA (* Applicable only for REA)',
          patterns: IT_STANDARD_PATTERNS
        };
      }
      if (isITPIMSStandardType(stdType)) {
        return {
          label: 'IT-PIMS',
          shortLabel: 'PIMS',
          standardFallback: 'ISO/IEC 27701:2019',
          managementSystemLabel: 'PIMS',
          technicalAreaLabel: 'NACE/ IAF Code/ Technical Area Applicable &',
          mandayBasis: 'Mandays as per Annex B of ISO/IEC 27006 & as per PS 9.1.4 of ISO 27006-2',
          reviewerLabel: 'NACE/IAF Code/ Technical Area/ Category Code of Reviewer',
          businessSectorPlaceholder: 'e.g. IAF 33',
          appendixTitleSuffix: 'TEMPORARY & MULTI SITES ORGANISATION',
          documentedInfoLabel: 'Any significant changes to the PIMS documented information - Triggering a need of Stage 1 before REA (* Applicable only for REA)',
          patterns: IT_PIMS_STANDARD_PATTERNS
        };
      }
      if (isITISMSStandardType(stdType)) {
        return {
          label: 'IT - ISMS',
          shortLabel: 'ISMS',
          standardFallback: 'ISO/IEC 27001:2022',
          managementSystemLabel: 'MS',
          technicalAreaLabel: 'NACE/ IAF Code/ Technical Area Applicable &',
          mandayBasis: 'Mandays as per Annex B of ISO/IEC 27006 & as per PS 9.1.4 of ISO 27006-2',
          reviewerLabel: 'NACE/IAF Code/ Technical Area/ Category Code of Reviewer',
          businessSectorPlaceholder: 'e.g. IAF 33',
          appendixTitleSuffix: 'TEMPORARY & MULTI SITES ORGANISATION',
          documentedInfoLabel: 'Any significant changes to the MS documented information - Triggering a need of Stage 1 before REA (* Applicable only for REA)',
          patterns: IT_ISMS_STANDARD_PATTERNS
        };
      }
      return {
        label: 'IT - BCMS',
        shortLabel: 'BCMS',
        standardFallback: 'ISO 22301:2019',
        managementSystemLabel: 'BCMS',
        technicalAreaLabel: "Client's Business Sector",
        mandayBasis: 'Mandays as per ISO 22301 / BCMS audit duration requirements',
        reviewerLabel: 'Client Documents Sector Reviewer',
        businessSectorPlaceholder: 'e.g. IAF-22',
        appendixTitleSuffix: 'TEMPORARY & MULTI SITES ORGANISATION-NA',
        documentedInfoLabel: 'Any significant changes to the BCMS documented information - Triggering a need of Stage 1 before REA (* Applicable only for REA)',
        patterns: IT_BCMS_STANDARD_PATTERNS
      };
    }

    function isFullReviewStandardType(stdType) {
      const selected = String(stdType || '').toLowerCase();
      return selected === 'iso' || selected === 'mdqms' || selected === 'mdr' || selected === 'food' || selected === 'it_schemes' || selected === 'it' || selected === 'it_isms' || selected === 'it_pims';
    }

    function textMatchesFoodScheme(value) {
      if (!value) return false;
      return FOOD_STANDARD_PATTERNS.some(function (token) {
        return String(value).toUpperCase().includes(token);
      });
    }

    function textMatchesAnyITScheme(value) {
      if (!value) return false;
      return IT_STANDARD_PATTERNS.some(function (token) {
        return String(value).toUpperCase().includes(token);
      });
    }

    function textMatchesMDQMSScheme(value) {
      if (!value) return false;
      return MDQMS_STANDARD_PATTERNS.some(function (token) {
        return String(value).toUpperCase().includes(token);
      });
    }

    function textMatchesMDRScheme(value) {
      if (!value) return false;
      return MDR_STANDARD_PATTERNS.some(function (token) {
        return String(value).toUpperCase().includes(token);
      });
    }

    function textMatchesITScheme(value, stdType) {
      if (!value) return false;
      const patterns = stdType ? getITStandardConfig(stdType).patterns : IT_STANDARD_PATTERNS;
      return patterns.some(function (token) {
        return String(value).toUpperCase().includes(token);
      });
    }

    function getFoodSchemeReference(standardNames) {
      const text = normalizeStandardList(standardNames).join(' ').toUpperCase();
      return text.includes('FSSC') ? FOOD_REFERENCE_FSSC_22000 : FOOD_REFERENCE_ISO_22003;
    }

    function updateFoodSchemeReference(stdType, standardNames, options) {
      const foodMode = isFoodSchemeType(stdType);
      const wrapper = document.getElementById('food_reference_field');
      const input = document.getElementById('scheme_reference');
      setDisplayState(wrapper, foodMode);
      if (!input) return;

      if (!foodMode) {
        input.value = '';
        delete input.dataset.autoFoodReference;
        return;
      }

      const sourceNames = standardNames && normalizeStandardList(standardNames).length
        ? standardNames
        : (document.getElementById('management_standard')?.value || '');
      const referenceText = getFoodSchemeReference(sourceNames);
      const shouldForce = !!(options && options.force);
      if (shouldForce || !input.value || input.dataset.autoFoodReference === 'true') {
        input.value = referenceText;
        input.dataset.autoFoodReference = 'true';
      }
    }

    function standardPayloadText(stdKey, payload) {
      return [
        stdKey,
        payload?.display_name,
        payload?.standard_name,
        payload?.b001c_content?.standard,
        payload?.b001_content?.standard,
        payload?.b001c_content?.FSMS,
        payload?.b001_content?.FSMS,
        payload?.b001c_content?.HACCP,
        payload?.b001_content?.HACCP,
        payload?.b001c_content?.MDQMS,
        payload?.b001_content?.MDQMS,
        payload?.b001c_content?.IT_SMS,
        payload?.b001_content?.IT_SMS,
        payload?.b001c_content?.ISMS,
        payload?.b001_content?.ISMS,
        payload?.b001c_content?.BCMS,
        payload?.b001_content?.BCMS
      ].flatMap(function (item) {
        return normalizeStandardList(item);
      }).join(' ');
    }

    function getStandardEntriesForType(lead, stdType) {
      const standards = lead?.standards || {};
      const entries = Object.entries(standards);
      if (isMDQMSStandardType(stdType)) {
        const mdqmsEntries = entries.filter(function ([stdKey, payload]) {
          const text = standardPayloadText(stdKey, payload);
          return textMatchesMDQMSScheme(stdKey) || textMatchesMDQMSScheme(text);
        });
        return mdqmsEntries.length ? mdqmsEntries : entries.filter(function ([stdKey]) { return stdKey === 'iso'; });
      }
      if (isMDRStandardType(stdType)) {
        const mdrEntries = entries.filter(function ([stdKey, payload]) {
          const text = standardPayloadText(stdKey, payload);
          return textMatchesMDRScheme(stdKey) || textMatchesMDRScheme(text);
        });
        return mdrEntries.length ? mdrEntries : entries.filter(function ([stdKey]) { return stdKey === 'iso'; });
      }
      if (isITStandardType(stdType)) {
        const itEntries = entries.filter(function ([stdKey, payload]) {
          const text = standardPayloadText(stdKey, payload);
          return textMatchesITScheme(stdKey, stdType) || textMatchesITScheme(text, stdType);
        });
        return itEntries.length ? itEntries : entries.filter(function ([stdKey]) { return stdKey === 'iso'; });
      }
      if (!isFoodSchemeType(stdType)) {
        return entries.filter(function ([stdKey, payload]) {
          const text = standardPayloadText(stdKey, payload);
          return !textMatchesFoodScheme(stdKey) && !textMatchesFoodScheme(text) &&
            !textMatchesMDQMSScheme(stdKey) && !textMatchesMDQMSScheme(text) &&
            !textMatchesMDRScheme(stdKey) && !textMatchesMDRScheme(text) &&
            !textMatchesAnyITScheme(stdKey) && !textMatchesAnyITScheme(text);
        });
      }

      const foodEntries = entries.filter(function ([stdKey, payload]) {
          const text = standardPayloadText(stdKey, payload);
          return textMatchesFoodScheme(stdKey) || textMatchesFoodScheme(text);
      });
      return foodEntries.length ? foodEntries : entries.filter(function ([stdKey]) { return stdKey === 'iso'; });
    }

    function getPrimaryStandardPayload(lead, stdType) {
      const entries = getStandardEntriesForType(lead, stdType);
      if (entries.length) return entries[0][1] || {};
      return lead?.standards?.iso || {};
    }

    /** Extract B001 content regardless of key variant */
    function getB001Content(lead, stdType) {
      const payload = getPrimaryStandardPayload(lead, stdType || getCurrentStandardType());
      return payload?.b001c_content || payload?.b001_content || lead?.standards?.iso?.b001c_content || lead?.standards?.iso?.b001_content || {};
    }

    function getB001BaseContent(lead, fallbackContent, stdType) {
      const payload = getPrimaryStandardPayload(lead, stdType || getCurrentStandardType());
      return payload?.b001_content || fallbackContent || getB001Content(lead, stdType) || {};
    }

    function getStandardNamesForType(lead, stdType, fallbackB001) {
      const entries = getStandardEntriesForType(lead, stdType);
      const names = [];

      entries.forEach(function ([stdKey, payload]) {
        const rawName = payload?.display_name || payload?.standard_name || payload?.b001c_content?.standard || payload?.b001_content?.standard || stdKey;
        normalizeStandardList(rawName).forEach(function (name) {
          if (isFoodSchemeType(stdType) && !textMatchesFoodScheme(name)) return;
          if (isMDQMSStandardType(stdType) && !textMatchesMDQMSScheme(name)) return;
          if (isMDRStandardType(stdType) && !textMatchesMDRScheme(name)) return;
          if (isITStandardType(stdType) && !textMatchesITScheme(name, stdType)) return;
          if (!isFoodSchemeType(stdType) && !isMDQMSStandardType(stdType) && !isMDRStandardType(stdType) && !isITStandardType(stdType) &&
            (textMatchesFoodScheme(name) || textMatchesMDQMSScheme(name) || textMatchesMDRScheme(name) || textMatchesAnyITScheme(name))) return;
          names.push(name);
        });
      });

      if (!names.length && fallbackB001) {
        normalizeStandardList(fallbackB001.standard).forEach(function (name) {
          if (isFoodSchemeType(stdType)) {
            if (textMatchesFoodScheme(name)) names.push(name);
            return;
          }
          if (isMDQMSStandardType(stdType)) {
            if (textMatchesMDQMSScheme(name)) names.push(name);
            return;
          }
          if (isMDRStandardType(stdType)) {
            if (textMatchesMDRScheme(name)) names.push(name);
            return;
          }
          if (isITStandardType(stdType)) {
            if (textMatchesITScheme(name, stdType)) names.push(name);
            return;
          }
          if (!textMatchesFoodScheme(name) && !textMatchesMDQMSScheme(name) && !textMatchesMDRScheme(name) && !textMatchesAnyITScheme(name)) names.push(name);
        });
      }

      return dedupeStandardNames(names);
    }

    function dedupeStandardNames(names) {
      const seen = new Set();
      return normalizeStandardList(names).filter(function (name) {
        const clean = String(name || '').trim();
        const key = clean.toUpperCase().replace(/\s+/g, ' ');
        if (!clean || seen.has(key)) return false;
        seen.add(key);
        return true;
      });
    }

    function normalizeStandardList(rawStandard) {
      if (!rawStandard) return [];
      if (Array.isArray(rawStandard)) {
        return rawStandard.flatMap(function (item) {
          return normalizeStandardList(item);
        });
      }
      if (typeof rawStandard === 'string') {
        const trimmed = rawStandard.trim();
        if (!trimmed) return [];
        try {
          const parsed = JSON.parse(trimmed);
          if (Array.isArray(parsed)) {
            return parsed.flatMap(function (item) {
              return normalizeStandardList(item);
            });
          }
          if (parsed && typeof parsed === 'object') {
            return normalizeStandardList(parsed.standard || parsed.standards || parsed.name || parsed.standardName || Object.values(parsed));
          }
        } catch (e) {
          // Fall through to comma-separated parsing.
        }
        return trimmed.split(',').map(function (item) {
          return item.trim();
        }).filter(Boolean);
      }
      if (typeof rawStandard === 'object') {
        return Object.values(rawStandard).flatMap(function (item) {
          return normalizeStandardList(item);
        }).filter(Boolean);
      }
      return [String(rawStandard)].filter(Boolean);
    }

    function getAcknowledgeStatus(lead, stdType) {
      const payload = getPrimaryStandardPayload(lead, stdType || getCurrentStandardType());
      const status = payload.status;
      if (status !== undefined && status !== null && String(status).trim() !== '') {
        return displayStatusLabel(status);
      }
      return '';
    }

    function displayStatusLabel(value) {
      const text = String(value ?? '').trim().toLowerCase();
      if (!text) return '';
      if (['0', 'pending'].includes(text)) return 'Pending';
      if (['1', 'true', 'yes', 'y', 'completed', 'complete', 'done'].includes(text)) return 'Completed';
      if (['2', 'false', 'no', 'n', 'in progress', 'in-progress', 'progress'].includes(text)) return 'In Process';
      if (['3', 'in review', 'review'].includes(text)) return 'In Review';
      return String(value);
    }

    function renderStandardStatusTable(lead, stdType) {
      const tbody = document.getElementById('standard_status_table_body');
      if (!tbody) return;

      const rows = getStandardEntriesForType(lead, stdType || getCurrentStandardType()).map(function ([stdKey, payload]) {
        const standardName = payload?.display_name || payload?.standard_name || payload?.b001c_content?.standard || payload?.b001_content?.standard || stdKey;
        const status = payload?.status || payload?.b001c_content?.status || payload?.b001_content?.status || '';
        const source = payload?.b001c_content ? 'B001C' : 'B001';
        const standardNames = normalizeStandardList(standardName).filter(function (name) {
          if (isFoodSchemeType(stdType)) return textMatchesFoodScheme(name);
          if (isMDQMSStandardType(stdType)) return textMatchesMDQMSScheme(name);
          if (isMDRStandardType(stdType)) return textMatchesMDRScheme(name);
          if (isITStandardType(stdType)) return textMatchesITScheme(name, stdType);
          return !textMatchesFoodScheme(name) && !textMatchesMDQMSScheme(name) && !textMatchesMDRScheme(name) && !textMatchesAnyITScheme(name);
        });
        return {
          standardName: standardNames.join(', ') || (isFoodSchemeType(stdType) ? 'Food Scheme' : (isMDQMSStandardType(stdType) ? 'MDQMS (ISO 13485)' : (isITStandardType(stdType) ? getITStandardConfig(stdType).label : stdKey.toUpperCase()))),
          status: displayStatusLabel(status),
          source: source
        };
      }).filter(function (row) {
        return row.standardName && row.standardName !== 'ISO';
      });

      if (!rows.length) {
        tbody.innerHTML = '<tr><td colspan="3" class="text-center text-muted">No standard details available for this lead.</td></tr>';
        setValue('standard', '', true);
        setValue('acknowledge', '', true);
        return;
      }

      tbody.innerHTML = rows.map(function (row) {
        return '<tr>' +
          '<td>' + row.standardName + '</td>' +
          '<td class="text-center">' + (row.status || '-') + '</td>' +
          '<td class="text-center">' + row.source + '</td>' +
          '</tr>';
      }).join('');

      setValue('standard', dedupeStandardNames(rows.map(function (row) { return row.standardName; })).join(', '), true);
      setValue('acknowledge', rows.map(function (row) { return row.status || '-'; }).join(', '), true);
    }

    /** CSRF token from cookie */
    function getCSRFToken() {
      const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
      return cookie ? cookie.trim().split('=')[1] : '';
    }

    /** Safe field setter — only fills if the field exists and is currently empty/default */
    function setValue(nameOrId, value, force) {
      if (value === undefined || value === null || value === '') return;
      const el = document.querySelector(`[name="${nameOrId}"]`) ||
        document.getElementById(nameOrId);
      if (!el) return;
      if (force || !el.value || el.value === 'NA' || el.value === '') {
        el.value = value;
      }
    }

    /** Get value from named field */
    function getVal(name) {
      const fields = Array.from(document.querySelectorAll(`[name="${name}"]`));
      const visibleField = fields.find(function (field) { return !isFieldHidden(field); });
      if (visibleField) return visibleField.value || '';
      return fields[0]?.value || document.getElementById(name)?.value || '';
    }

    function isFieldHidden(field, stopAt) {
      let el = field;
      while (el && el !== document && el !== stopAt) {
        if (el.nodeType === 1) {
          const style = window.getComputedStyle ? window.getComputedStyle(el) : null;
          if (el.hidden || el.style?.display === 'none' || style?.display === 'none' || style?.visibility === 'hidden') {
            return true;
          }
        }
        el = el.parentElement;
      }
      return false;
    }

    function getB001FullAddress(b001, answers, lead) {
      const rawAnswers = b001?.header?.Answers || {};
      const candidates = [
        getB001HeaderAnswerByQuestion(b001, ['Main Site 1', 'Main Site 1*', 'Main Site']),
        rawAnswers.address,
        rawAnswers['address[]'],
        getB001HeaderAnswerByQuestion(b001, ['Site Address']),
        getB001HeaderAnswerByQuestion(b001, ['Manufacturing Site Address']),
        getB001HeaderAnswerByQuestion(b001, ['Location Address']),
        getB001HeaderAnswerByQuestion(b001, ['Registered Office Address']),
        getB001HeaderAnswerByQuestion(b001, ['Address']),
        answers?.Key6,
        lead?.lead_obj?.address,
        [lead?.lead_obj?.district, lead?.lead_obj?.state, lead?.lead_obj?.country].filter(Boolean).join(', ')
      ];
      return candidates.map(function (item) {
        if (Array.isArray(item)) return item.map(function (part) { return String(part || '').trim(); }).find(Boolean) || '';
        return String(item || '').trim();
      }).find(Boolean) || '';
    }

    function renderHeaderLocationField(value, textareaMode) {
      const locationContainer = document.getElementById('location-container');
      if (!locationContainer) return;
      const safeValue = escapeHtml(value || '');
      locationContainer.innerHTML = textareaMode
        ? '<textarea class="form-control b012-mdr-address-textarea" name="location[]" rows="3" readonly>' + safeValue + '</textarea>'
        : '<input type="text" class="form-control" name="location[]" value="' + safeValue + '" readonly>';
    }

    const REVIEW_AT_HO_FIXED_NAME = QEO_REVIEWER_NAME;

    function setReviewAtHoFixedName() {
      const input = document.getElementById('review_at_ho_fixed_name');
      if (input) input.value = isFoodSchemeType() ? FOOD_REVIEWER_NAME : (isMDQMSStandardType() ? MDQMS_REVIEWER_NAME : REVIEW_AT_HO_FIXED_NAME);
    }

    function normalizeB001QuestionText(value) {
      return String(value || '')
        .replace(/\s+/g, ' ')
        .replace(/:$/, '')
        .trim()
        .toLowerCase();
    }

    function extractNumericText(value) {
      const match = String(value ?? '').replace(/,/g, '').match(/-?\d+(\.\d+)?/);
      return match ? match[0] : '';
    }

    function getB001Annex1IntegrationTotal(b001) {
      const annex1 = b001?.header_annex1 || {};
      const questions = annex1?.Questions || {};
      const answers = annex1?.Answers || {};
      let fallbackSum = 0;
      let hasFallbackRating = false;

      for (const key of Object.keys(answers)) {
        const rows = answers[key];
        if (!Array.isArray(rows)) continue;

        const headers = Array.isArray(questions[key]) ? questions[key] : [];
        const pointIndex = headers.findIndex(function (header) {
          const normalizedHeader = normalizeB001QuestionText(header);
          return normalizedHeader.includes('integrated') && normalizedHeader.includes('point');
        });
        const ratingIndex = headers.findIndex(function (header) {
          const normalizedHeader = normalizeB001QuestionText(header);
          return normalizedHeader.includes('self-rating') || normalizedHeader.includes('rating');
        });

        for (const row of rows) {
          let pointText = '';
          let ratingValue = '';

          if (Array.isArray(row)) {
            pointText = row[pointIndex >= 0 ? pointIndex : 0] || '';
            ratingValue = row[ratingIndex >= 0 ? ratingIndex : 1] || '';
          } else if (row && typeof row === 'object') {
            const pointKey = Object.keys(row).find(function (rowKey) {
              const normalizedKey = normalizeB001QuestionText(rowKey);
              return normalizedKey.includes('integrated') && normalizedKey.includes('point');
            });
            const ratingKey = Object.keys(row).find(function (rowKey) {
              const normalizedKey = normalizeB001QuestionText(rowKey);
              return normalizedKey.includes('self-rating') || normalizedKey.includes('rating');
            });
            pointText = pointKey ? row[pointKey] : '';
            ratingValue = ratingKey ? row[ratingKey] : '';
          }

          const normalizedPoint = normalizeB001QuestionText(pointText);
          const numericRating = extractNumericText(ratingValue);

          if (normalizedPoint.includes('total')) {
            return numericRating || String(ratingValue || '').trim();
          }

          if (numericRating !== '') {
            fallbackSum += Number(numericRating);
            hasFallbackRating = true;
          }
        }
      }

      return hasFallbackRating ? String(fallbackSum) : '';
    }

    function getB001SectionAnswerByQuestion(section, expectedQuestions) {
      const questions = section?.Questions || {};
      const answers = section?.Answers || {};
      const expected = expectedQuestions.map(normalizeB001QuestionText);

      const matchedKey = Object.keys(questions).find(function (key) {
        const question = questions[key];
        if (Array.isArray(question)) {
          return question.some(function (item) {
            const normalizedQuestion = normalizeB001QuestionText(item);
            return expected.some(function (expectedText) {
              return normalizedQuestion === expectedText ||
                normalizedQuestion.includes(expectedText) ||
                expectedText.includes(normalizedQuestion);
            });
          });
        }
        if (typeof question !== 'string') return false;
        const normalizedQuestion = normalizeB001QuestionText(question);
        return expected.some(function (expectedText) {
          return normalizedQuestion === expectedText ||
            normalizedQuestion.includes(expectedText) ||
            expectedText.includes(normalizedQuestion);
        });
      });

      if (!matchedKey) return '';

      const matchedQuestion = questions[matchedKey];
      const matchedAnswer = answers[matchedKey];
      if (Array.isArray(matchedQuestion) && Array.isArray(matchedAnswer)) {
        const matchedIndex = matchedQuestion.findIndex(function (item) {
          const normalizedQuestion = normalizeB001QuestionText(item);
          return expected.some(function (expectedText) {
            return normalizedQuestion === expectedText ||
              normalizedQuestion.includes(expectedText) ||
              expectedText.includes(normalizedQuestion);
          });
        });
        return matchedIndex >= 0 ? matchedAnswer[matchedIndex] : '';
      }

      return matchedAnswer;
    }

    function getB001HeaderAnswerByQuestion(b001, expectedQuestions) {
      return getB001SectionAnswerByQuestion(b001.header, expectedQuestions);
    }

    function isB001Yes(value) {
      return normalizeB001QuestionText(value) === 'yes';
    }

    function isB001No(value) {
      return normalizeB001QuestionText(value) === 'no';
    }

    function getB001AppendixRowsByHeader(section, requiredHeaders) {
      const questions = section?.Questions || {};
      const answers = section?.Answers || {};
      const required = requiredHeaders.map(normalizeB001QuestionText);

      const matchedKey = Object.keys(questions).find(function (key) {
        const headers = questions[key];
        if (!Array.isArray(headers)) return false;
        const normalizedHeaders = headers.map(normalizeB001QuestionText);
        return required.every(function (requiredHeader) {
          return normalizedHeaders.some(function (header) {
            return header === requiredHeader || header.includes(requiredHeader) || requiredHeader.includes(header);
          });
        });
      });

      return matchedKey && Array.isArray(answers[matchedKey]) ? answers[matchedKey] : [];
    }

    function getB001AppendixTableByHeader(section, requiredHeaders) {
      const questions = section?.Questions || {};
      const answers = section?.Answers || {};
      const required = requiredHeaders.map(normalizeB001QuestionText);

      const matchedKey = Object.keys(questions).find(function (key) {
        const headers = questions[key];
        if (!Array.isArray(headers)) return false;
        const normalizedHeaders = headers.map(normalizeB001QuestionText);
        return required.every(function (requiredHeader) {
          return normalizedHeaders.some(function (header) {
            return header === requiredHeader || header.includes(requiredHeader) || requiredHeader.includes(header);
          });
        });
      });

      return {
        headers: matchedKey && Array.isArray(questions[matchedKey]) ? questions[matchedKey] : [],
        rows: matchedKey && Array.isArray(answers[matchedKey]) ? answers[matchedKey] : []
      };
    }

    function getB001AppendixCell(row, headers, candidateHeaders) {
      const expected = candidateHeaders.map(normalizeB001QuestionText);

      if (Array.isArray(row)) {
        const index = headers.findIndex(function (header) {
          const normalizedHeader = normalizeB001QuestionText(header);
          return expected.some(function (expectedHeader) {
            return normalizedHeader === expectedHeader ||
              normalizedHeader.includes(expectedHeader) ||
              expectedHeader.includes(normalizedHeader);
          });
        });
        return index >= 0 ? row[index] || '' : '';
      }

      if (row && typeof row === 'object') {
        const key = Object.keys(row).find(function (rowKey) {
          const normalizedKey = normalizeB001QuestionText(rowKey);
          return expected.some(function (expectedHeader) {
            return normalizedKey === expectedHeader ||
              normalizedKey.includes(expectedHeader) ||
              expectedHeader.includes(normalizedKey);
          });
        });
        return key ? row[key] || '' : '';
      }

      return '';
    }

    function getB001MultisiteRows(b001) {
      const table = getB001AppendixTableByHeader(b001.header_appendix1, [
        'Site Name',
        'Site Address',
        'Manpower'
      ]);

      return table.rows.map(function (row) {
        return {
          site_name: getB001AppendixCell(row, table.headers, ['Site Name']),
          address: getB001AppendixCell(row, table.headers, ['Site Address']),
          activity: getB001AppendixCell(row, table.headers, ['Activity/Processes', 'Activity / Processes']),
          scope: getB001AppendixCell(row, table.headers, ['*Scope of Certification / Sub-scope', 'Scope of Certification / Sub-scope']),
          manpower: getB001AppendixCell(row, table.headers, ['Manpower']),
          shifts: getB001AppendixCell(row, table.headers, ['Shifts'])
        };
      }).filter(function (site) {
        return Object.values(site).some(function (value) {
          return String(value || '').trim() !== '';
        });
      });
    }

    function getB001TemporarySiteCount(b001) {
      const rows = getB001AppendixRowsByHeader(b001.header_appendix1, [
        'Temporary Site Location',
        'Total Employees',
        'Activities'
      ]);

      return rows.filter(function (row) {
        if (Array.isArray(row)) return row.some(function (cell) { return String(cell || '').trim() !== ''; });
        if (row && typeof row === 'object') return Object.values(row).some(function (cell) { return String(cell || '').trim() !== ''; });
        return false;
      }).length;
    }

    function getB001MultisiteCount(b001) {
      const rows = getB001AppendixRowsByHeader(b001.header_appendix1, [
        'Site Name',
        'Site Address',
        'Activity/Processes'
      ]);

      return rows.filter(function (row) {
        if (Array.isArray(row)) return row.some(function (cell) { return String(cell || '').trim() !== ''; });
        if (row && typeof row === 'object') return Object.values(row).some(function (cell) { return String(cell || '').trim() !== ''; });
        return false;
      }).length;
    }

    function getAppendixAVisibilityFromB001(b001, stdType) {
      const operateMultiSite = getB001HeaderAnswerByQuestion(b001, [
        'Do you operate Multi-Site or Temporary Site'
      ]);
      const multisiteNotApplicable = getB001SectionAnswerByQuestion(b001.header_appendix1, [
        'Mark if Multisite(s) are not applicable'
      ]);
      const tempSiteNotApplicable = getB001SectionAnswerByQuestion(b001.header_appendix1, [
        'Mark if Temporary Site(s) are not applicable'
      ]);

      const canShowAppendix = isB001Yes(operateMultiSite);
      const hasTemporarySites = getB001TemporarySiteCount(b001) > 0;
      const hasMultisiteRows = getB001MultisiteCount(b001) > 0;
      const showFull = canShowAppendix && isB001Yes(multisiteNotApplicable);
      const showTemporaryCount = canShowAppendix &&
        (isB001Yes(tempSiteNotApplicable) || (!tempSiteNotApplicable && hasTemporarySites));
      const showMultisiteCount = showFull || (canShowAppendix && hasMultisiteRows);

      if ((isFoodSchemeType(stdType) || isMDQMSStandardType(stdType) || isMDRStandardType(stdType)) && canShowAppendix) {
        return {
          show: true,
          showTemporaryCount: true,
          showMultisiteCount: true,
          showFull: isFoodSchemeType(stdType)
        };
      }

      return {
        show: showFull || showTemporaryCount || showMultisiteCount,
        showTemporaryCount: showTemporaryCount,
        showMultisiteCount: showMultisiteCount,
        showFull: showFull
      };
    }

    function getAppendixASummaryTable(index) {
      const appendix = document.querySelector('.appendix-a');
      const summaryNames = ['temporary', 'multisite'];
      const namedTable = appendix?.querySelector('[data-appendix-summary="' + summaryNames[index] + '"]');
      if (namedTable) return namedTable;
      const tables = appendix?.querySelectorAll('.card > .table-responsive table');
      return tables && tables[index] ? tables[index] : null;
    }

    function getAppendixASummaryValues(index) {
      const table = getAppendixASummaryTable(index);
      const getTableVal = function (name) {
        return table?.querySelector('[name="' + name + '"]')?.value || '';
      };

      return {
        total: getTableVal('total_temp_sites'),
        sampling: {
          initial: getTableVal('sample_initial'),
          sa1: getTableVal('sample_sa1'),
          sa2: getTableVal('sample_sa2'),
          rea: getTableVal('sample_rea')
        }
      };
    }

    function setAppendixASummaryValues(index, total, sampling) {
      const table = getAppendixASummaryTable(index);
      if (!table) return;

      const setTableVal = function (name, value) {
        const input = table.querySelector('[name="' + name + '"]');
        if (input && value !== undefined && value !== null) input.value = value;
      };

      setTableVal('total_temp_sites', total);
      if (sampling) {
        setTableVal('sample_initial', sampling.initial);
        setTableVal('sample_sa1', sampling.sa1);
        setTableVal('sample_sa2', sampling.sa2);
        setTableVal('sample_rea', sampling.rea);
      }
    }

    function populateAppendixATemporarySiteCount(b001) {
      const count = getB001TemporarySiteCount(b001);
      const topTable = getAppendixASummaryTable(0);
      if (!topTable) return;

      const siteText = count + ' ' + (count === 1 ? 'site' : 'sites');
      const totalInput = topTable.querySelector('[name="total_temp_sites"]');
      if (totalInput) totalInput.value = count;

      ['sample_initial', 'sample_sa1', 'sample_sa2', 'sample_rea'].forEach(function (name) {
        const input = topTable.querySelector('[name="' + name + '"]');
        if (input) input.value = siteText;
      });
    }

    function populateAppendixAMultisiteCount(b001) {
      const count = getB001MultisiteCount(b001);
      const multiTable = getAppendixASummaryTable(1);
      if (!multiTable) return;

      const locationText = 'CF + ' + count + ' ' + (count === 1 ? 'Location' : 'Locations');
      const totalInput = multiTable.querySelector('[name="total_temp_sites"]');
      if (totalInput) totalInput.value = count;

      ['sample_initial', 'sample_sa1', 'sample_sa2', 'sample_rea'].forEach(function (name) {
        const input = multiTable.querySelector('[name="' + name + '"]');
        if (input) input.value = locationText;
      });
    }

    function setAppendixASiteValue(name, value) {
      const field = document.querySelector('[name="' + name + '"]');
      if (field) field.value = value === undefined || value === null ? '' : value;
    }

    function getAppendixALocationLabels(stdType) {
      if (isFoodSchemeType(stdType)) {
        return ['Central Function', 'Location 1', 'Location 2', 'Location 3', 'Location 4', 'Location 5', 'Location 6'];
      }
      return ['Central Function', 'Location 1', 'Location 2', 'Location 3'];
    }

    function getAppendixASiteFieldName(baseName, index, stdType) {
      return (isFoodSchemeType(stdType) ? 'food_' : '') + baseName + '_' + index;
    }

    function getAppendixASiteFieldValue(baseName, index, stdType) {
      return getVal(getAppendixASiteFieldName(baseName, index, stdType));
    }

    function setAppendixASiteFieldValue(baseName, index, value, stdType) {
      setAppendixASiteValue(getAppendixASiteFieldName(baseName, index, stdType), value);
    }

    const FOOD_APPENDIX_A_FIELDS = [
      'food_ho_location_address',
      'food_ho_activities',
      'food_ho_audit_mandays',
      'food_offsite_total',
      'food_offsite_type',
      'food_offsite_activities',
      'food_offsite_audit_mandays',
      'food_sites_above_20',
      'food_additional_sites_to_audit',
      'food_sites_to_be_audited'
    ];

    function getFoodAppendixAData() {
      return FOOD_APPENDIX_A_FIELDS.reduce(function (data, fieldName) {
        data[fieldName] = getVal(fieldName);
        return data;
      }, {});
    }

    function applyFoodAppendixAData(data) {
      if (!data || typeof data !== 'object') return;
      FOOD_APPENDIX_A_FIELDS.forEach(function (fieldName) {
        if (Object.prototype.hasOwnProperty.call(data, fieldName)) {
          setAppendixASiteValue(fieldName, data[fieldName]);
        }
      });
    }

    const FOOD_APPENDIX_CONVERSION_ROWS = [
      { key: 'effective', label: 'No. of Effective Personnel', lines: ['No. of Effective', 'Personnel'] },
      { key: 'industrial_service', label: 'Industrial Staff: (100%) Production/ Service Provision/ QA', lines: ['Industrial Staff: (100%)', 'Production/ Service Provision/ QA'] },
      { key: 'office', label: 'Office Staff: (100%) (Management/ Admin/ HR/ Office Staff)', lines: ['Office Staff: (100%)', 'Management/ Admin/ HR/ Office Staff'] },
      { key: 'industrial', label: 'Industrial Staff: (100%) Production/ Service Provision/QA', lines: ['Industrial Staff: (100%)', 'Production/ Service Provision/QA'] },
      { key: 'contractual', label: 'Contractual Technical Employees (100%)', lines: ['Contractual Technical', 'Employees (100%)'] },
      { key: 'unskilled', label: 'Unskilled workers (25%)', lines: ['Unskilled workers', '(25%)'] },
      { key: 'temporary', label: 'Temporaries/ Casuals/ Trainees (10%)', lines: ['Temporaries/ Casuals', 'Trainees (10%)'] },
      { key: 'part_time', label: 'Part Time Employees (50%)', lines: ['Part Time Employees', '(50%)'] }
    ];

    function getFoodCategoryLabelHtml(row) {
      const lines = Array.isArray(row.lines) && row.lines.length ? row.lines : [row.label];
      return lines.slice(0, 2).map(function (line) {
        return '<span>' + line + '</span>';
      }).join('');
    }

    function renderFoodAppendixConversionTable() {
      const container = document.getElementById('food_appendix_conversion_table_container');
      if (!container || container.dataset.rendered === '1') return;
      const locations = getAppendixALocationLabels('food');
      const headerCells = locations.map(function (location) {
        return '<th colspan="2">' + location + '</th>';
      }).join('');
      const subHeaderCells = locations.map(function () {
        return '<th class="food-conv-col">Actual</th><th class="food-conv-col">Conv.</th>';
      }).join('');
      const colGroup = '<col class="food-category-col">' + locations.map(function () {
        return '<col class="food-measure-col"><col class="food-measure-col">';
      }).join('');
      const bodyRows = FOOD_APPENDIX_CONVERSION_ROWS.map(function (row) {
        const inputs = locations.map(function (_location, index) {
          return '<td><input type="number" step="0.01" class="form-control form-control-sm text-center" name="food_conv_' + row.key + '_actual_' + index + '"></td>' +
            '<td><input type="number" step="0.01" class="form-control form-control-sm text-center" name="food_conv_' + row.key + '_conversion_' + index + '"></td>';
        }).join('');
        return '<tr><th class="food-category-cell food-category-label">' + getFoodCategoryLabelHtml(row) + '</th>' + inputs + '</tr>';
      }).join('');

      container.innerHTML = '<table class="food-appendix-table mb-0 text-center" id="food_appendix_conversion_table">' +
        '<colgroup>' + colGroup + '</colgroup>' +
        '<thead><tr class="food-conversion-company-row"><th>Company</th><td colspan="' + (locations.length * 2) + '">' +
        '<input type="text" class="form-control form-control-sm" name="multi_site_company_name" placeholder="Enter Company Name"></td></tr>' +
        '<tr><th class="food-category-cell" rowspan="2">Category</th>' + headerCells + '</tr><tr class="food-conversion-subhead">' + subHeaderCells + '</tr></thead>' +
        '<tbody>' + bodyRows + '</tbody></table>';
      container.dataset.rendered = '1';
    }

    function renderFoodAppendixDetailCards() {
      const container = document.getElementById('food_appendix_detail_grid');
      const sourceTable = document.getElementById('multi_site_main_table');
      if (!container || !sourceTable || container.dataset.rendered === '1') return;

      const foodRows = Array.from(sourceTable.querySelectorAll('tr.food-appendix-main-row'));
      if (!foodRows.length) return;

      const headerRow = foodRows[0];
      const locationRows = foodRows.slice(1, 4);
      const auditRows = foodRows.slice(4);

      let pendingAuditSubRows = 0;
      auditRows.forEach(function (row) {
        const headers = Array.from(row.children).filter(function (cell) {
          return cell.tagName === 'TH';
        });
        if (!headers.length) return;
        headers.forEach(function (header) {
          header.classList.remove('food-audit-group-label', 'food-audit-full-label', 'food-audit-sub-label');
        });

        const firstHeader = headers[0];
        const rowSpan = parseInt(firstHeader.getAttribute('rowspan') || '1', 10);
        const colSpan = parseInt(firstHeader.getAttribute('colspan') || '1', 10);

        if (rowSpan > 1 && headers.length > 1) {
          firstHeader.classList.add('food-audit-group-label');
          headers[1].classList.add('food-audit-sub-label');
          pendingAuditSubRows = rowSpan - 1;
        } else if (pendingAuditSubRows > 0) {
          firstHeader.classList.add('food-audit-sub-label');
          pendingAuditSubRows -= 1;
        } else if (colSpan > 1) {
          firstHeader.classList.add('food-audit-full-label');
        } else {
          firstHeader.classList.add('food-audit-group-label');
        }
      });

      container.innerHTML =
        '<div class="food-detail-card food-location-card">' +
          '<div class="food-detail-card-title"><i class="ri-map-pin-line"></i><span>Locations Details</span></div>' +
          '<div class="food-detail-table-wrap"><table class="food-detail-table"><tbody id="food_locations_detail_body"></tbody></table></div>' +
        '</div>' +
        '<div class="food-detail-card food-audit-card">' +
          '<div class="food-detail-card-title"><i class="ri-team-line"></i><span>Audit &amp; Man-days Details</span></div>' +
          '<div class="food-detail-table-wrap"><table class="food-detail-table"><tbody id="food_audit_detail_body"></tbody></table></div>' +
        '</div>';

      const locationBody = document.getElementById('food_locations_detail_body');
      const auditBody = document.getElementById('food_audit_detail_body');
      if (!locationBody || !auditBody) return;

      locationBody.appendChild(headerRow);
      locationRows.forEach(function (row) {
        locationBody.appendChild(row);
      });

      const auditHeaderRow = headerRow.cloneNode(true);
      const auditHeaderLabel = auditHeaderRow.querySelector('th');
      if (auditHeaderLabel) auditHeaderLabel.classList.add('food-audit-full-label');
      auditBody.appendChild(auditHeaderRow);
      auditRows.forEach(function (row) {
        auditBody.appendChild(row);
      });

      container.dataset.rendered = '1';
    }

    function getFoodAppendixConversionData() {
      renderFoodAppendixConversionTable();
      const locations = getAppendixALocationLabels('food');
      return {
        locations: locations,
        rows: FOOD_APPENDIX_CONVERSION_ROWS.map(function (row) {
          return {
            key: row.key,
            label: row.label,
            values: locations.map(function (_location, index) {
              return {
                actual: getVal('food_conv_' + row.key + '_actual_' + index),
                conversion: getVal('food_conv_' + row.key + '_conversion_' + index)
              };
            })
          };
        })
      };
    }

    function applyFoodAppendixConversionData(data) {
      if (!data || typeof data !== 'object' || !Array.isArray(data.rows)) return;
      renderFoodAppendixConversionTable();
      data.rows.forEach(function (row) {
        if (!row || !row.key || !Array.isArray(row.values)) return;
        row.values.forEach(function (value, index) {
          setAppendixASiteValue('food_conv_' + row.key + '_actual_' + index, value?.actual);
          setAppendixASiteValue('food_conv_' + row.key + '_conversion_' + index, value?.conversion);
        });
      });
    }

    function populateAppendixAMultisiteDetails(lead, b001) {
      const selectedStdType = getCurrentStandardType();
      const siteCount = getAppendixALocationLabels(selectedStdType).length;
      const sites = getB001MultisiteRows(b001).slice(0, siteCount);
      const companyName = getB001HeaderAnswerByQuestion(b001, ['Company Name', 'Company Name*']) ||
        lead?.lead_obj?.company_name ||
        lead?.lead_name ||
        '';

      setAppendixASiteValue('multi_site_company_name', companyName);

      for (let i = 0; i < siteCount; i++) {
        const site = sites[i] || {};
        setAppendixASiteFieldValue('site_addr', i, site.address || '', selectedStdType);
        setAppendixASiteFieldValue('site_emp', i, extractNumericText(site.manpower) || '', selectedStdType);
        setAppendixASiteFieldValue('site_shifts', i, site.shifts || '', selectedStdType);
      }
    }

    function normalizeAppendixAVisibility(show, countOnly) {
      if (show && typeof show === 'object') {
        const showFull = !!show.showFull;
        const showTemporaryCount = !!show.showTemporaryCount;
        const showMultisiteCount = !!show.showMultisiteCount || showFull;
        return {
          show: !!show.show || showTemporaryCount || showMultisiteCount,
          showTemporaryCount: showTemporaryCount,
          showMultisiteCount: showMultisiteCount,
          showFull: showFull
        };
      }

      const shouldShow = !!show;
      const showFull = shouldShow && !countOnly;
      return {
        show: shouldShow,
        showTemporaryCount: shouldShow,
        showMultisiteCount: showFull,
        showFull: showFull
      };
    }

    function getAppendixAHeading(visibility) {
      if (isFoodSchemeType()) {
        return 'APPENDIX A- B012 TEMPORARY SITES/ OFF-SITES & MULTI SITE ORGANIZATION';
      }
      if (isMDQMSStandardType()) {
        return 'Appendix A: Temporary & Multi-Site Organisation';
      }
      if (isMDRStandardType()) {
        return 'APPENDIX A - B012 TEMPORARY SITE & MULTI SITE ORGANIZATION';
      }
      if (visibility.showTemporaryCount && visibility.showMultisiteCount) {
        return 'Appendix A: Temporary & Multi-Site Organisation';
      }
      if (visibility.showTemporaryCount) {
        return 'Appendix A: Temporary-Site Organisation';
      }
      if (visibility.showMultisiteCount) {
        return 'Appendix A: Multi-Site Organisation';
      }
      return 'Appendix A: Temporary & Multi-Site Organisation';
    }

    function applyAppendixALabelMode(appendix, foodMode) {
      appendix.querySelectorAll('[data-food-html][data-qeo-html]').forEach(function (label) {
        label.innerHTML = foodMode ? label.dataset.foodHtml : label.dataset.qeoHtml;
      });
      appendix.querySelectorAll('[data-food-colspan][data-qeo-colspan]').forEach(function (cell) {
        cell.colSpan = parseInt(foodMode ? cell.dataset.foodColspan : cell.dataset.qeoColspan, 10);
      });
    }

    function setAppendixAVisible(show, countOnly) {
      const visibility = normalizeAppendixAVisibility(show, countOnly);
      document.querySelectorAll('.appendix-a').forEach(function (appendix) {
        const foodMode = isFoodSchemeType();
        const mdqmsMode = isMDQMSStandardType();
        const mdrMode = isMDRStandardType();
        setDisplayState(appendix, visibility.show, 'block');
        appendix.classList.toggle('food-appendix-mode', foodMode || mdqmsMode || mdrMode);
        appendix.classList.toggle('mdqms-appendix-mode', mdqmsMode || mdrMode);
        appendix.classList.toggle('mdr-appendix-mode', mdrMode);
        appendix.classList.toggle('qeo-appendix-mode', !foodMode && !mdqmsMode && !mdrMode);
        applyAppendixALabelMode(appendix, foodMode);
        if (mdqmsMode || mdrMode) {
          const mdqmsMultisiteTitle = appendix.querySelector('.food-multisite-programme-title');
          const existingMultisiteTitle = appendix.querySelector('.appendix-multisite-title');
          if (mdqmsMultisiteTitle) {
            mdqmsMultisiteTitle.textContent = 'Three Years Programme on Sampling Basis for Multi-Site Organization';
          }
          if (mdqmsMultisiteTitle && existingMultisiteTitle) {
            existingMultisiteTitle.insertAdjacentElement('afterend', mdqmsMultisiteTitle);
          }
        }
        if (foodMode) {
          renderFoodAppendixConversionTable();
          renderFoodAppendixDetailCards();
        }
        if (mdrMode) {
          const locationTitle = appendix.querySelector('.mdqms-location-details-title span');
          const auditTitle = appendix.querySelector('.mdqms-audit-mandays-title span');
          const categoryLabel = appendix.querySelector('.mdqms-audit-mandays-table tbody tr:nth-child(2) th');
          if (locationTitle) locationTitle.textContent = 'Audit Programme for locations/sites in Temporary Site & Multi Site Organization';
          if (auditTitle) auditTitle.textContent = 'Audit Team and Final Audit Man-days';
          if (categoryLabel) categoryLabel.textContent = 'Relevant NACE Code';
        }
        const card = appendix.querySelector('.card');
        if (!card) return;
        card.style.setProperty('border', foodMode ? '0' : '2px solid #333', 'important');
        const header = card.querySelector('.card-header');
        if (header) {
          if (foodMode) {
            header.classList.remove('bg-dark', 'text-white');
            header.classList.add('text-center');
            header.textContent = 'APPENDIX A- B012 TEMPORARY SITES/ OFF-SITES & MULTI SITE ORGANIZATION';
          } else if (mdqmsMode || mdrMode) {
            header.classList.remove('bg-dark', 'text-white');
            header.classList.add('text-center');
            header.textContent = getAppendixAHeading(visibility);
          } else {
            header.classList.add('bg-dark', 'text-white');
            header.classList.remove('text-center');
            header.textContent = getAppendixAHeading(visibility);
          }
        }

        Array.from(card.children).forEach(function (child, index) {
          const isHeader = index === 0;
          const isFoodOnly = child.classList.contains('food-appendix-only');
          const isQeoOnly = child.classList.contains('qeo-appendix-only');
          const isFoodMultisiteTitle = child.classList.contains('food-multisite-programme-title');
          const isTemporarySummary = child.classList.contains('appendix-temp-summary');
          const isMultisiteTitle = child.classList.contains('appendix-multisite-title');
          const isMultisiteSummary = child.classList.contains('appendix-multisite-summary');
          const isAuditTitle = child.classList.contains('appendix-audit-title');
          const isMainDetail = child.classList.contains('appendix-main-detail');
          const isFoodTemporaryTitle = child.classList.contains('food-temp-programme-title');
          const isMDQMSLocationDetails = child.classList.contains('mdqms-location-details-card');
          const isMDQMSAuditMandays = child.classList.contains('mdqms-audit-mandays-card');
          const isMDQMSEmployeeConversion = child.classList.contains('mdqms-employee-conversion-card');
          const isMDQMSReductionJustification = child.classList.contains('mdqms-reduction-justification-card');
          const isMDQMSIncreaseJustification = child.classList.contains('mdqms-increase-justification-card');
          const isMDQMSAppendixProgramme = mdqmsMode && (isFoodTemporaryTitle || isTemporarySummary || isMultisiteTitle || isFoodMultisiteTitle || isMultisiteSummary || ((isMDQMSLocationDetails || isMDQMSAuditMandays || isMDQMSEmployeeConversion || isMDQMSReductionJustification || isMDQMSIncreaseJustification) && visibility.showMultisiteCount));
          const isMDRAppendixProgramme = mdrMode && ((isMDQMSLocationDetails || isMDQMSAuditMandays) && visibility.showMultisiteCount);

          if (isHeader ||
            (isFoodOnly && foodMode && visibility.showFull) ||
            (isQeoOnly && !foodMode && !mdrMode && visibility.showFull) ||
            isMDQMSAppendixProgramme ||
            isMDRAppendixProgramme ||
            (isTemporarySummary && visibility.showTemporaryCount && !mdrMode) ||
            ((isMultisiteTitle || isMultisiteSummary) && visibility.showMultisiteCount && !mdrMode) ||
            ((isAuditTitle || isMainDetail) && visibility.showFull) ||
            (!isFoodOnly && !isQeoOnly && !isTemporarySummary && !isMultisiteTitle && !isMultisiteSummary && !isAuditTitle && !isMainDetail && !isMDQMSLocationDetails && !isMDQMSAuditMandays && !isMDQMSEmployeeConversion && !isMDQMSReductionJustification && !isMDQMSIncreaseJustification && visibility.showFull)) {
            setDisplayState(child, true);
          } else {
            setDisplayState(child, false);
          }
        });
      });
    }

    const APPENDIX_B_STAGE_KEYS = ['pra', 'ra', 'sa1', 'sa2', 'rea'];
    const FOOD_APPENDIX_B_SECTIONS = [
      {
        area: 'General review',
        rows: [
          { item: 'Unannounced audit', na: [0, 1, 4] },
          { item: 'Audit Objectives and criteria' },
          { item: 'B059 FSMS/HACCP/FSSC Questionnaire' },
          { item: 'Site Tour' },
          { item: 'Opening and Closing Meetings' },
          { item: 'Multiple Sites (if applicable)' },
          { item: 'Working Hours (location wise) (if applicable)' },
          { item: 'Management system at temporary sites (if applicable)' },
          { item: 'Readiness of FSMS/HACCP/FSSC Implementation' }
        ]
      },
      {
        area: 'Shift Coverage',
        rows: [
          { item: 'General Shift (G)' },
          { item: 'Morning Shift A (if applicable)' },
          { item: 'Day Shift B (if applicable)' },
          { item: 'Night Shift C / Shift 3 (if applicable)' }
        ]
      },
      {
        area: 'Follow-Up',
        rows: [
          { item: 'Re-audit (tick if applicable)' },
          { item: 'Results of Previous Audits', type: 'text' },
          { item: 'Review of Closure Evidence' },
          { item: 'Nonconformities / Observations / Opportunities for Improvement (OFI)' },
          { item: 'Further Improvement Raised During Last Visit' }
        ]
      },
      {
        area: 'Changes',
        rows: [
          { item: 'Changes identified', type: 'text' },
          { item: 'Any unresolved results', type: 'text' }
        ]
      },
      {
        area: 'Regulatory & Statutory Requirements',
        rows: [
          { item: 'Statutory / Regulatory / Technological / Other Requirements' }
        ]
      },
      {
        area: 'Context of the organization',
        rows: [
          { item: 'organization and its context' },
          { item: 'Needs and expectations' },
          { item: 'scope of the FSMS' }
        ]
      },
      {
        area: 'Leadership',
        rows: [
          { item: 'Leadership and commitment' },
          { item: 'Policy' },
          { item: 'Organizational roles, responsibilities, and authorities' }
        ]
      },
      {
        area: 'Planning',
        rows: [
          { item: 'Actions to address risks and opportunities' },
          { item: 'Objectives of the FSMS and planning to achieve them' },
          { item: 'Planning of changes' }
        ]
      },
      {
        area: 'Support',
        rows: [
          { item: 'Resources' },
          { item: 'Competence' },
          { item: 'Awareness' },
          { item: 'Communication' },
          { item: 'Documented Information' }
        ]
      },
      {
        area: 'Operations',
        rows: [
          { item: 'Process flow Chart / Process Flow Diagram' },
          { item: 'Operational planning and control' },
          { item: 'Prerequisite programmes (PRPs)' },
          { item: 'Traceability system' },
          { item: 'Emergency preparedness and response' },
          { item: 'Hazard Control' },
          { item: 'Control of monitoring and measuring' },
          { item: 'Verification related to PRPs and the hazard control plan' },
          { item: 'Control of product and process nonconformities' }
        ]
      },
      {
        area: 'Performance Evaluation',
        rows: [
          { item: 'Monitoring, measurement, analysis and evaluation' },
          { item: 'Internal audit' },
          { item: 'Management Review' }
        ]
      },
      {
        area: 'Improvement',
        rows: [
          { item: 'Nonconformity and corrective action' },
          { item: 'Continual Improvement' },
          { item: 'Update of FSMS' }
        ]
      },
      {
        area: 'Use of Marks & Certifications',
        rows: [
          { item: 'Use of BSCIC & Accreditation logo/ mark / symbol' }
        ]
      },
      {
        area: 'FSSC Requirements',
        rows: [
          { item: 'ISO/TS 22002-X series (whichever applicable) verification (All Clauses)' },
          { item: 'Management of services and purchased materials' },
          { item: 'Product labelling and printed material' },
          { item: 'Food Defense' },
          { item: 'Food Fraud Mitigation' },
          { item: 'Logo Use' },
          { item: 'Management of Allergens' },
          { item: 'Environment Monitoring' },
          { item: 'Food Safety and Quality culture' },
          { item: 'Quality Control' },
          { item: 'Transport, Storage and Warehousing' },
          { item: 'Hazard control and measures for preventing cross-contamination' },
          { item: 'PRP inspection verification' },
          { item: 'Product design and development' },
          { item: 'Equipment management' },
          { item: 'Food loss and waste (Excluding Cat. I)' },
          { item: 'Communication Requirements' },
          { item: 'Interpretation Articles requirements' },
          { item: 'BOS decision list requirements' }
        ]
      },
      {
        area: 'Review Date & Comments',
        rows: [
          { item: 'Certification reviewer', type: 'text' },
          { item: 'Final Comments Section', type: 'text' },
          { item: 'Review Date', type: 'date' }
        ]
      }
    ];

    function escapeHtml(value) {
      return String(value || '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    }

    function renderFoodAppendixBTable() {
      const container = document.getElementById('food_appendix_b_table_container');
      if (!container || container.dataset.rendered === '1') return;

      let rowIndex = 0;
      const bodyRows = FOOD_APPENDIX_B_SECTIONS.map(function (section) {
        return section.rows.map(function (row, rowInSectionIndex) {
          const areaCell = rowInSectionIndex === 0
            ? '<th class="food-ap-area" rowspan="' + section.rows.length + '">' + escapeHtml(section.area) + '</th>'
            : '';
          const cells = APPENDIX_B_STAGE_KEYS.map(function (_stage, stageIndex) {
            const fieldName = 'food_ap_' + rowIndex + '_' + stageIndex;
            if (row.na && row.na.indexOf(stageIndex) !== -1) {
              return '<td class="food-ap-plan fw-bold">NA</td>';
            }
            if (row.type === 'text') {
              return '<td class="food-ap-plan"><input type="text" class="form-control form-control-sm" name="' + fieldName + '"></td>';
            }
            if (row.type === 'date') {
              return '<td class="food-ap-plan"><input type="date" class="form-control form-control-sm" name="' + fieldName + '"></td>';
            }
            return '<td class="food-ap-plan"><input type="checkbox" name="' + fieldName + '"></td>';
          }).join('');
          const html = '<tr>' + areaCell + '<td class="food-ap-item" data-checklist-label="1">' + escapeHtml(row.item) + '</td>' + cells + '</tr>';
          rowIndex += 1;
          return html;
        }).join('');
      }).join('');

      container.innerHTML =
        '<table class="food-appendix-b-table" id="food_appendix_b_table">' +
        '<thead>' +
        '<tr>' +
        '<th class="food-ap-area">Audit Area / Process</th>' +
        '<th class="food-ap-item">Checklist Items</th>' +
        '<th class="food-ap-plan">Pre-Registration Audit</th>' +
        '<th class="food-ap-plan">Registration Audit</th>' +
        '<th class="food-ap-plan">SA1</th>' +
        '<th class="food-ap-plan">SA2</th>' +
        '<th class="food-ap-plan">Recertification</th>' +
        '</tr>' +
        '<tr>' +
        '<th></th><th></th>' +
        '<th>Planned</th><th>Planned</th><th>Planned</th><th>Planned</th><th>Planned</th>' +
        '</tr>' +
        '</thead>' +
        '<tbody>' + bodyRows + '</tbody>' +
        '</table>';
      container.dataset.rendered = '1';
    }

    const IT_BCMS_APPENDIX_B_LABELS = [
      'Audit objective and criteria',
      'Site Tour',
      'Opening/Closing Meeting',
      'Working Hours (location wise)',
      'General Shift (G)',
      'Morning Shift A (if applicable)',
      'Day Shift B (if applicable)',
      'Night Shift C (if applicable)',
      'Review of Documented Information and Readiness of BCMS Implementation',
      'B093 BCMS Questionnaire',
      'Leadership',
      'Top Management',
      'Planning /Risks and Opportunities',
      'Business Continuity Operation Planning & Control',
      'Strategies and Solutions',
      'Business Continuity Plan & Procedures',
      'Response Structure',
      'Monitoring , Measurement Analysis and Evaluation',
      'Competence/HR/Training Processes',
      'Use of Logo / Marks/ CAP / CAT / Others',
      'Management system at temporary sites (if applicable)',
      'Multiple Sites (if applicable)',
      'Results of previous audits such as findings Review of Closure evidences of Nonconformities / Observations / Opportunities for Further Improvement raised'
    ];

    const IT_ISMS_APPENDIX_B_LABELS = [
      'Audit objective and criteria',
      'Site Tour',
      'Opening/Closing Meeting',
      'Working Hours (location wise)',
      'General Shift (G)',
      'Morning Shift A (if applicable)',
      'Day Shift B (if applicable)',
      'Night Shift C (if applicable)',
      'Review of Documented Information and Readiness of ISMS Implementation',
      'ISMS/PIMS Questionnaire B072',
      'CISO (Chief Information Security Officer) / Operations',
      'Top Management',
      'Clause 4 (ISMS Specific)',
      'Clause 5 (ISMS Specific)',
      'Clause 6 (ISMS Specific)',
      'Clause 7',
      'Clause 8',
      'A.5 Organizational Controls',
      'A.6 People Controls',
      'A.7 Physical Controls',
      'A.8 Technological Controls',
      'Review of Documented Information and Readiness of PIMS Implementation',
      'Clause 4 (PIMS Specific)',
      'Clause 5 (PIMS Specific)',
      'Clause 6 (PIMS Specific)',
      'Clause 7',
      'Clause 8',
      'Annex A controls (For PII Controllers)',
      'Annex B controls (For PII Processors)',
      'Clause 9',
      'Clause 10',
      'Use of Logo / Marks/ CAP / CAT / Others',
      'Management system at temporary sites (if applicable)',
      'Multiple Sites (if applicable)',
      'Results of previous audits such as findings Review of Closure evidences of Nonconformities / Observations / Opportunities for Further Improvement raised'
    ];

    const IT_BCMS_APPENDIX_B_REMOVE_LABELS = new Set([
      'Design & Development of Products and Services',
      'Design for EnMS',
      'Transportation, Storage & Delivery and Outsource Process',
      'Waste Management system of organization',
      'Control of External Provided Process, Products and Services (Supplier, Storage & Delivery Related)',
      'Production & Service Provision',
      'Performance Evaluation / Monitoring and Measuring Resources',
      'Emergency Preparedness and response/ Mock Drill',
      'Monitoring, measurement, analysis and evaluation of energy performance and the EnMS',
      'HR Related Processes',
      'Complaints Management',
      'Use of Logo / Marks / CAP / CAT / Others',
      'Management system at temporary sites (if applicable)',
      'Multiple Sites (if applicable)',
      'Results of previous audits such as findings Review of Closure evidences of Nonconformities / Observations / Opportunities for further improvement raised during last visit',
      'Integrated audits, changes in certification requirements, changes in legal requirements, changes in accreditation requirements'
    ]);

    const IT_BCMS_APPENDIX_B_REMOVE_INDEXES = new Set([
      23, // Design & Development of Products and Services
      25, // Transportation, Storage & Delivery and Outsource Process
      27, // Control of External Provided Process, Products and Services
      28, // Production & Service Provision
      29, // Performance Evaluation / Monitoring and Measuring Resources
      31, // Monitoring, measurement, analysis and evaluation of energy performance and the EnMS
      37, // Results of previous audits
      38  // Integrated audits / changes
    ]);

    const MDQMS_APPENDIX_B_ROWS = [
      { label: 'Audit objective and criteria', checks: [1, 1, 1, 1, 1] },
      { label: 'Site Tour', checks: [1, 1, 1, 1, 1] },
      { label: 'Opening/Closing Meeting', checks: [1, 1, 1, 1, 1] },
      { label: 'Products/Medical Devices mentioned in scope', checks: [1, 1, 1, 1, 1] },
      { label: 'Working Hours (location wise)', type: 'text' },
      { label: 'General Shift (G)', checks: [1, 1, 1, 1, 1] },
      { label: 'Morning Shift A (if applicable)', type: 'text' },
      { label: 'Day Shift B (if applicable)', type: 'text' },
      { label: 'Night Shift C (if applicable)', type: 'text' },
      { label: 'Review of Documented Information and Readiness of MD-QMS Implementation', checks: [1, 1, 0, 0, 1] },
      { label: 'Statutory /Regulatory / Technological /Other Requirements', checks: [1, 1, 1, 1, 1] },
      { label: 'Top Management - Management Responsibility', checks: [0, 1, 1, 1, 1] },
      { label: 'B073 MDQMS Questionnaire', checks: [1, 1, 1, 1, 1] },
      { label: 'Risks Associated with Medical devices', checks: [0, 1, 1, 1, 1] },
      { label: 'Medical Device File', checks: [1, 1, 1, 1, 1] },
      { label: 'Production', checks: [0, 1, 1, 1, 1] },
      { label: 'Quality Control', checks: [0, 1, 1, 1, 1] },
      { label: 'Internal Audits', checks: [0, 1, 1, 1, 1] },
      { label: 'Labelling, Identification & Traceability Requirements related to the Product', checks: [0, 1, 1, 1, 1] },
      { label: 'Supplier Management/ Purchasing/Storage Warehousing', checks: [0, 1, 0, 1, 1] },
      { label: 'Complaints Management', checks: [0, 1, 1, 1, 1] },
      { label: 'Competence/HR/Training Processes', checks: [0, 0, 1, 0, 1] },
      { label: 'Use of Logo / Marks/ CAP / CAT / Others', checks: [0, 1, 1, 1, 1] },
      { label: 'Management system at temporary sites (if applicable)', checks: [0, 0, 0, 0, 0] },
      { label: 'Multiple Sites (if applicable)', checks: [0, 0, 0, 0, 0] },
      { label: 'Results of previous audits such as findings Review of Closure evidences of Nonconformities / Observations / Opportunities for Further Improvement raised during last visit', checks: [0, 1, 1, 1, 1] }
    ];

    const MDQMS_APPENDIX_B_NOTES = [
      'This plan may change based on circumstances.',
      'Auditor to place tick in boxes indicating a full plan. This is required to be updated upon each Audit. Please cutoff in ink if Not Applicable.',
      'Auditor to include temporary sites in this table in consent with client. This is required to be updated upon each Audit.',
      'Please refer B073MDQMS Questionnaire & PM003A-M for details. Please also refer to B019s &MDQMS Main Master Auditor Qualification Master Register Competence Analysis.',
      'Relevant Stage auditor may justify any change in selection or addition in auditing the Functions/Processes/Activities.',
      'Please refer PM008 Audit Reporting Structure of Assessment Report Pack and relevant e-Report B030s versions to be used for audit reporting. Its left hand side part of checklist acts in alignment with above parameters for management system requirements to be audited.'
    ];

    function normalizeAppendixBLabel(value) {
      return String(value || '').replace(/\s+/g, ' ').trim();
    }

    function selectOptions(values, selectedValue) {
      return values.map(function (value) {
        const selected = value === selectedValue ? ' selected' : '';
        return '<option value="' + escapeHtml(value) + '"' + selected + '>' + escapeHtml(value || '-- Select --') + '</option>';
      }).join('');
    }

    function renderMDRLabel(value) {
      return escapeHtml(value).replace(/&lt;br&gt;/g, '<br>');
    }

    function renderMDRMandaysBlock() {
      return '<div class="table-responsive b012-mdr-point19-wrap" id="b012_mdr_point19_block">' +
        '<table class="table table-bordered mb-0 align-middle b012-mdr-point19-shell">' +
        '<colgroup><col class="b012-mdr-point19-serial-col"><col></colgroup>' +
        '<tbody><tr>' +
        '<td class="text-center fw-bold b012-mdr-point19-serial">19.</td>' +
        '<td class="p-0">' +
        '<table class="table table-bordered mb-0 text-center align-middle b012-mdr-mandays-table">' +
        '<thead>' +
        '<tr>' +
        '<th colspan="2" class="text-start">Man days</th>' +
        '<th colspan="2">Quoted Man-days</th>' +
        '<th colspan="2">Quoted Man-days</th>' +
        '<th colspan="2">Quoted Man-days</th>' +
        '</tr>' +
        '</thead>' +
        '<tbody>' +
        '<tr>' +
        '<td rowspan="2" class="text-start b012-mdr-md-label">TRA &amp; OA</td>' +
        '<td rowspan="2"><input type="text" name="mdr_19_total_tra_oa" class="form-control form-control-sm text-center" value="0 MD"></td>' +
        '<td>TRA</td>' +
        '<td><input type="text" name="mdr_19_pre_tra" class="form-control form-control-sm text-center" value="0.00 MD"></td>' +
        '<td>TRA</td>' +
        '<td><input type="text" name="mdr_19_contract_tra" class="form-control form-control-sm text-center" value="0.00 MD"></td>' +
        '<td>TRA</td>' +
        '<td><input type="text" name="mdr_19_post_tra" class="form-control form-control-sm text-center"></td>' +
        '</tr>' +
        '<tr>' +
        '<td>OA</td>' +
        '<td><input type="text" name="mdr_19_pre_oa" class="form-control form-control-sm text-center" value="0.00 MD"></td>' +
        '<td>OA</td>' +
        '<td><input type="text" name="mdr_19_contract_oa" class="form-control form-control-sm text-center" value="0.00 MD"></td>' +
        '<td>OA</td>' +
        '<td><input type="text" name="mdr_19_post_oa" class="form-control form-control-sm text-center"></td>' +
        '</tr>' +
        '<tr>' +
        '<td class="text-start">Report writing</td>' +
        '<td colspan="7"><input type="text" name="mdr_19_report_writing" class="form-control form-control-sm" value="0.0 MD"></td>' +
        '</tr>' +
        '</tbody>' +
        '</table>' +
        '</td>' +
        '</tr></tbody>' +
        '</table>' +
        '</div>';
    }

    function renderMDRPostMandaysNotesBlock() {
      return '<div class="b012-mdr-post19-notes" id="b012_mdr_post19_notes_block">' +
        '<div class="mb-3">' +
        '<label class="form-label">Statutory /Regulatory /Other Requirements:</label>' +
        '<input type="text" name="mdr_statutory_requirements" class="form-control">' +
        '</div>' +
        '<div class="mb-3">' +
        '<label class="form-label">Non Applicable Clauses (if any):</label>' +
        '<input type="text" name="mdr_non_applicable_requirements" class="form-control">' +
        '</div>' +
        '<div class="mb-3">' +
        '<label class="form-label">Please justify if any other/night shift are to be included in the audit plan or if to be excluded.<br>If yes, please consider the activities and processes that take place during shift working</label>' +
        '<textarea name="mdr_shift_exclusion_justification" class="form-control" rows="3"></textarea>' +
        '</div>' +
        '<div class="mb-3">' +
        '<label class="form-label fw-bold text-decoration-underline fst-italic">Justification and Calculations Notes:</label>' +
        '<textarea name="mdr_justification_calculations_notes" class="form-control" rows="6"></textarea>' +
        '</div>' +
        '</div>';
    }

    function renderMDRContractReviewTable(mdrMode) {
      const table = document.getElementById('iso_review_table');
      if (!table) return;
      if (!table.dataset.b012DefaultColgroup) {
        table.dataset.b012DefaultColgroup = table.querySelector('colgroup')?.outerHTML || '';
        table.dataset.b012DefaultThead = table.querySelector('thead')?.innerHTML || '';
        table.dataset.b012DefaultTbody = table.querySelector('tbody')?.innerHTML || '';
      }

      const colgroup = table.querySelector('colgroup');
      const thead = table.querySelector('thead');
      const tbody = table.querySelector('tbody');
      if (!thead || !tbody) return;

      if (!mdrMode) {
        if (table.dataset.b012MdrRendered === '1') {
          if (colgroup) colgroup.outerHTML = table.dataset.b012DefaultColgroup;
          thead.innerHTML = table.dataset.b012DefaultThead;
          tbody.innerHTML = table.dataset.b012DefaultTbody;
          document.getElementById('b012_mdr_point19_block')?.remove();
          document.getElementById('b012_mdr_post19_notes_block')?.remove();
          table.dataset.b012MdrRendered = '0';
        }
        return;
      }

      if (colgroup) {
        colgroup.innerHTML =
          '<col class="b012-mdr-sno-col">' +
          '<col class="b012-mdr-stage-desc-col">' +
          '<col class="b012-mdr-status-col">' +
          '<col class="b012-mdr-status-col">' +
          '<col class="b012-mdr-status-col">';
      }

      thead.innerHTML =
        '<tr>' +
        '<th>S No.</th>' +
        '<th>Stage<br>DESCRIPTION</th>' +
        '<th>Pre-Contract</th>' +
        '<th>Contract</th>' +
        '<th>Post-Contract</th>' +
        '</tr>';

      tbody.innerHTML = MDR_CONTRACT_REVIEW_ROWS.map(function (row) {
        return row.labels.map(function (label, labelIndex) {
          const number = row.no;
          const rowKey = String(number) + '_' + String(labelIndex + 1);
          const isSelect = !/remarks|number of products|risk class|technical area|outsource|employees|accreditation|assessors|expert|reason|result|detailed|offsite|reviewed|verification/i.test(label);
          const field = function (stage) {
          const name = 'mdr_review_' + stage + '_' + rowKey;
          if (isSelect) {
            return '<select class="form-control form-control-sm" name="' + name + '">' + selectOptions(['', 'Y', 'N', 'NA', 'Accepted', 'Declined'], '') + '</select>';
          }
          return '<textarea class="form-control form-control-sm" rows="1" name="' + name + '"></textarea>';
        };
          return '<tr>' +
          (labelIndex === 0 ? '<td class="text-center fw-bold align-middle" rowspan="' + row.labels.length + '">' + number + '.</td>' : '') +
          '<td class="text-start">' + renderMDRLabel(label) + '</td>' +
          '<td>' + field('pre') + '</td>' +
          '<td>' + field('contract') + '</td>' +
          '<td>' + field('post') + '</td>' +
          '</tr>';
        }).join('');
      }).join('');

      let point19 = document.getElementById('b012_mdr_point19_block');
      if (!point19) {
        table.insertAdjacentHTML('afterend', renderMDRMandaysBlock());
      }
      point19 = document.getElementById('b012_mdr_point19_block');
      if (point19 && !document.getElementById('b012_mdr_post19_notes_block')) {
        point19.insertAdjacentHTML('afterend', renderMDRPostMandaysNotesBlock());
      }
      table.dataset.b012MdrRendered = '1';
    }

    function renderMDRAppendixBTable(mdrMode) {
      const table = document.getElementById('qeo_appendix_b_checklist_table');
      const thead = table?.querySelector('thead');
      const tbody = table?.querySelector('tbody');
      if (!thead || !tbody) return;
      if (!table.dataset.b012DefaultThead) table.dataset.b012DefaultThead = thead.innerHTML;
      if (!tbody.dataset.b012DefaultHtml) tbody.dataset.b012DefaultHtml = tbody.innerHTML;

      if (!mdrMode) {
        if (table.dataset.b012MdrRendered === '1') {
          thead.innerHTML = table.dataset.b012DefaultThead;
          tbody.innerHTML = tbody.dataset.b012DefaultHtml;
          document.getElementById('b012_mdr_appendix_b_org_block')?.remove();
          table.dataset.b012MdrRendered = '0';
        }
        return;
      }

      const mdrOrgName = getVal('ap_org_name') || getVal('company_name');
      if (!document.getElementById('b012_mdr_appendix_b_org_block')) {
        table.insertAdjacentHTML('beforebegin',
          '<div class="b012-mdr-appendix-b-org" id="b012_mdr_appendix_b_org_block">' +
          '<label>Organisation Name:</label>' +
          '<input type="text" name="mdr_ap_org_name" class="form-control" value="' + escapeHtml(mdrOrgName) + '">' +
          '</div>'
        );
      }
      thead.innerHTML =
        '<tr>' +
        '<th colspan="2">Functions / Processes /<br>Activities</th>' +
        '<th>Forth Schedule<br>(TRA)</th>' +
        '<th>Fifth Schedule<br>(OA)</th>' +
        '</tr>';

      const scheduleRows =
        '<tr>' +
        '<td colspan="2" class="text-start">Man day(s)</td>' +
        '<td><input type="text" name="mdr_ap_md_tra" class="form-control form-control-sm border-0" value="0.0"></td>' +
        '<td><input type="text" name="mdr_ap_md_oa" class="form-control form-control-sm border-0" value="0.00"></td>' +
        '</tr>' +
        '<tr>' +
        '<td colspan="2" class="text-start">MM / YYYY</td>' +
        '<td><input type="text" name="mdr_ap_my_tra" class="form-control form-control-sm border-0" value="0/00"></td>' +
        '<td><input type="text" name="mdr_ap_my_oa" class="form-control form-control-sm border-0" value="0/00"></td>' +
        '</tr>';

      const checklistRows = MDR_APPENDIX_B_ROWS.map(function (row, rowIndex) {
        const cells = [0, 1].map(function (stageIndex) {
          if (row.type === 'textarea') {
            return '<td><textarea class="form-control form-control-sm border-0" rows="' + (row.tall ? 5 : 2) + '" name="mdr_ap_textarea_' + rowIndex + '_' + stageIndex + '"></textarea></td>';
          }
          if (row.text) {
            return '<td><input type="text" class="form-control form-control-sm border-0 text-start" name="mdr_ap_text_' + rowIndex + '_' + stageIndex + '" value="' + escapeHtml(row.text[stageIndex] || '') + '"></td>';
          }
          const checked = row.checks && row.checks[stageIndex] ? ' checked' : '';
          return '<td class="text-center b012-tick-cell"><input type="checkbox"' + checked + ' name="mdr_ap_check_' + rowIndex + '_' + stageIndex + '" class="b012-tick-cell-input" data-tickable="1"></td>';
        }).join('');
        return '<tr><td colspan="2" data-checklist-label class="text-start">' + renderMDRLabel(row.label) + '</td>' + cells + '</tr>';
      }).join('');

      const finalRows =
        '<tr>' +
        '<td colspan="2" class="text-center fw-bold">Reaffirmation Status</td>' +
        '<td class="text-center fw-bold">Forth Schedule<br>(TRA)</td>' +
        '<td class="text-center fw-bold">Fifth Schedule<br>(OA)</td>' +
        '</tr>' +
        '<tr>' +
        '<td colspan="2" class="text-start">(Please re-affirm that the selected areas / processes / functions were adequately audited during this audit and changes if any are listed in below column) including any recommended / unresolved results of previous audits</td>' +
        '<td><textarea name="mdr_ap_reaffirm_tra" class="form-control form-control-sm border-0" rows="5"></textarea></td>' +
        '<td><textarea name="mdr_ap_reaffirm_oa" class="form-control form-control-sm border-0" rows="5"></textarea></td>' +
        '</tr>' +
        '<tr>' +
        '<td colspan="4" class="text-center fw-bold">Only to be filled by BSCIC HQ Compliance Dept.</td>' +
        '</tr>' +
        '<tr>' +
        '<td colspan="2" class="text-start"><label class="form-label mb-1">Review Date:</label><input type="date" name="compliance_review_date" class="form-control form-control-sm"></td>' +
        '<td class="text-start"><label class="form-label mb-1">Comments:</label><input type="text" name="compliance_comments" class="form-control form-control-sm"></td>' +
        '<td class="text-start"><label class="form-label mb-1">Certification Decision:</label><input type="text" name="certification_decision" class="form-control form-control-sm"></td>' +
        '</tr>' +
        '<tr>' +
        '<td colspan="4" class="text-start"><label class="form-label fw-bold mb-1">Changes / addition to functions (if any)</label><textarea name="changes_addition_details" class="form-control form-control-sm" rows="3"></textarea></td>' +
        '</tr>' +
        '<tr>' +
        '<td colspan="4" class="text-start"><label class="form-label fw-bold mb-1">Recommendation</label><textarea name="mdr_ap_recommendation" class="form-control form-control-sm" rows="3"></textarea></td>' +
        '</tr>' +
        '<tr>' +
        '<td colspan="4" class="text-start b012-mdr-ap-note">' +
        '<div class="b012-mdr-ap-note-title">Note:</div>' +
        '<ol class="mb-0 ps-3">' +
        '<li>This plan may change based on circumstances.</li>' +
        '<li>Assessor to place check mark in boxes indicating a full plan. This is required to be updated upon each Assessment. Please cutoff in ink if Not Applicable.</li>' +
        '<li>Assessor to include temporary sites in this table in consent with client. This is required to be updated upon each Assessment.</li>' +
        '<li>Relevant Stage auditor may justify any change in selection or addition in auditing the Functions/Processes/Activities.</li>' +
        '</ol>' +
        '</td>' +
        '</tr>';

      tbody.innerHTML = scheduleRows + checklistRows + finalRows;

      table.dataset.b012MdrRendered = '1';
      initialiseAppendixBTickCells(table);
    }

    function applyMDRAppendixBNotesMode(mdrMode) {
      const notes = document.getElementById('qeo_appendix_b_notes');
      if (!notes) return;
      if (!notes.dataset.b012DefaultHtml) notes.dataset.b012DefaultHtml = notes.innerHTML;
      if (!mdrMode) {
        if (notes.dataset.b012MdrRendered === '1') {
          notes.innerHTML = notes.dataset.b012DefaultHtml;
          notes.dataset.b012MdrRendered = '0';
        }
        return;
      }
      notes.innerHTML = '<b>Note:</b><ol class="mt-2 ps-3">' +
        MDR_APPENDIX_B_NOTES.map(function (note) { return '<li>' + escapeHtml(note) + '</li>'; }).join('') +
        '</ol>';
      notes.dataset.b012MdrRendered = '1';
    }

    function renderMDQMSAppendixBTable(mdqmsMode) {
      const table = document.getElementById('qeo_appendix_b_checklist_table');
      const tbody = table?.querySelector('tbody');
      if (!tbody) return;
      if (!tbody.dataset.b012DefaultHtml) {
        tbody.dataset.b012DefaultHtml = tbody.innerHTML;
      }
      if (!mdqmsMode) {
        if (tbody.dataset.b012MdqmsRendered === '1') {
          tbody.innerHTML = tbody.dataset.b012DefaultHtml;
          tbody.dataset.b012MdqmsRendered = '0';
        }
        return;
      }

      tbody.innerHTML = MDQMS_APPENDIX_B_ROWS.map(function (row, rowIndex) {
        const cells = APPENDIX_B_STAGE_KEYS.map(function (_stage, stageIndex) {
          if (row.type === 'text') {
            return '<td class="text-center"><input type="text" name="mdqms_ap_text_' + rowIndex + '_' + stageIndex + '"></td>';
          }
          const checked = row.checks && row.checks[stageIndex] ? ' checked' : '';
          return '<td class="text-center"><input type="checkbox"' + checked + ' name="mdqms_ap_check_' + rowIndex + '_' + stageIndex + '"></td>';
        }).join('');
        return '<tr><td>' + escapeHtml(row.label) + '</td>' + cells + '</tr>';
      }).join('');
      tbody.dataset.b012MdqmsRendered = '1';
    }

    function applyAppendixBNotesMode(mdqmsMode) {
      const notes = document.getElementById('qeo_appendix_b_notes');
      if (!notes) return;
      if (!notes.dataset.b012DefaultHtml) {
        notes.dataset.b012DefaultHtml = notes.innerHTML;
      }
      if (!mdqmsMode) {
        notes.innerHTML = notes.dataset.b012DefaultHtml;
        return;
      }
      notes.innerHTML = '<b>Note:</b><ol class="mt-2 ps-3">' +
        MDQMS_APPENDIX_B_NOTES.map(function (note) {
          return '<li>' + escapeHtml(note) + '</li>';
        }).join('') +
        '</ol>';
    }

    function applyITAppendixBAuditLabels(itMode) {
      const rows = document.querySelectorAll('#qeo_appendix_b_checklist_table tbody tr');
      rows.forEach(function (row, index) {
        const labelCell = row.cells && row.cells[0];
        if (!labelCell) return;
        if (!labelCell.dataset.b012DefaultLabel) {
          labelCell.dataset.b012DefaultLabel = labelCell.innerHTML;
        }
        const defaultLabel = normalizeAppendixBLabel(labelCell.dataset.b012DefaultLabel || labelCell.textContent);
        const currentLabel = normalizeAppendixBLabel(labelCell.textContent);
        const shouldRemoveITRow = IT_BCMS_APPENDIX_B_REMOVE_INDEXES.has(index)
          || IT_BCMS_APPENDIX_B_REMOVE_LABELS.has(defaultLabel)
          || IT_BCMS_APPENDIX_B_REMOVE_LABELS.has(currentLabel);
        setDisplayState(row, !(itMode && shouldRemoveITRow));
        const itLabels = isITISMSStandardType() ? IT_ISMS_APPENDIX_B_LABELS : IT_BCMS_APPENDIX_B_LABELS;
        if (itMode && itLabels[index]) {
          labelCell.textContent = itLabels[index];
        } else if (!itMode) {
          labelCell.innerHTML = labelCell.dataset.b012DefaultLabel;
        }
      });
    }

    function itIsmsAppendixBInput(name, value, tickable) {
      const tickClass = tickable ? ' b012-tick-cell-input' : '';
      const tickAttrs = tickable ? ' data-tickable="1" readonly aria-label="Click to toggle tick"' : '';
      return '<input type="text" name="' + name + '" class="form-control form-control-sm border-0 text-center' + tickClass + '" value="' + escapeHtml(value || '') + '"' + tickAttrs + '>';
    }

    function itIsmsAppendixBRow(label, values, nameBase, label2) {
      const vals = values || ['', '', '', '', ''];
      const hasTickValues = vals.some(function (value) { return value === '√'; });
      return '<tr>' +
        '<td class="text-start">' + label + '</td>' +
        '<td class="text-start">' + (label2 !== undefined ? label2 : '') + '</td>' +
        vals.map(function (value, idx) {
          return '<td' + (hasTickValues && value !== 'NA' ? ' class="b012-tick-cell"' : '') + '>' + itIsmsAppendixBInput(nameBase + '_' + idx, value, hasTickValues && value !== 'NA') + '</td>';
        }).join('') +
        '</tr>';
    }

    function setAppendixBTickVisual(input) {
      if (!input || input.dataset.tickable !== '1') return;
      input.closest('td')?.classList.toggle('is-ticked', input.value.trim() === '√');
    }

    function initialiseAppendixBTickCells(root) {
      (root || document).querySelectorAll('.b012-tick-cell-input[data-tickable="1"]').forEach(setAppendixBTickVisual);
    }

    function attachAppendixBTickHandlers() {
      const container = document.getElementById('appendix_b_container');
      if (!container || container.dataset.tickHandlersAttached === '1') return;
      container.dataset.tickHandlersAttached = '1';

      container.addEventListener('click', function (event) {
        const textTickInput = event.target.closest('.b012-tick-cell-input[data-tickable="1"]');
        const textTickCell = event.target.closest('.b012-tick-cell');
        if (textTickInput || textTickCell) {
          const input = textTickInput || textTickCell.querySelector('.b012-tick-cell-input[data-tickable="1"]');
          if (!input) return;
          input.value = input.value.trim() === '√' ? '' : '√';
          setAppendixBTickVisual(input);
          input.dispatchEvent(new Event('input', { bubbles: true }));
          input.dispatchEvent(new Event('change', { bubbles: true }));
          return;
        }

        const checkboxCell = event.target.closest('#qeo_appendix_b_checklist_table td, #food_appendix_b_table td');
        if (!checkboxCell || event.target.matches('input, textarea, select, button, a')) return;
        const checkbox = checkboxCell.querySelector('input[type="checkbox"]');
        if (!checkbox) return;
        checkbox.checked = !checkbox.checked;
        checkbox.dispatchEvent(new Event('change', { bubbles: true }));
      });
    }

    function renderITISMSAppendixBTable() {
      const block = document.getElementById('it_isms_appendix_b_block');
      if (!block || block.dataset.rendered === '1') return;
      const tick = '√';
      const allTick = [tick, tick, tick, tick, tick];
      const allNa = ['NA', 'NA', 'NA', 'NA', 'NA'];
      const stg1Na = ['NA', tick, tick, tick, tick];
      const allBlank = ['', '', '', '', ''];

      const rows = [
        ['Audit Registration Number (ARN)', ['VSPL/PRA/02/24', 'VSPL/RA/02/24', 'VSPL/SA/02/25', 'VSPL/SA/02/26', 'VSPL/REA/12/26'], 'it_isms_ap_arn'],
        ['Audit objective and criteria', allTick, 'it_isms_ap_audit_objective'],
        ['Site Tour', allTick, 'it_isms_ap_site_tour'],
        ['Opening/Closing Meeting', allTick, 'it_isms_ap_opening_closing'],
        ['Top Management', allTick, 'it_isms_ap_top_management'],
        ['Working Hours (location wise) (if applicable)', allNa, 'it_isms_ap_working_hours'],
        ['General Shift (G)', allTick, 'it_isms_ap_general_shift'],
        ['Morning Shift A (if applicable)', allNa, 'it_isms_ap_morning_shift'],
        ['Day Shift B (if applicable)', allNa, 'it_isms_ap_day_shift'],
        ['Night Shift C (if applicable)', allNa, 'it_isms_ap_night_shift'],
        ['Review of Documented Information and Readiness of ISMS Implementation/ Changes', [tick, 'NA', tick, tick, tick], 'it_isms_ap_isms_readiness'],
        ['Review of Documented Information and Readiness of PIMS Implementation/ Changes', allNa, 'it_isms_ap_pims_readiness'],
        ['Review of Documented Information and Readiness of QMS Implementation/ Changes', allNa, 'it_isms_ap_qms_readiness'],
        ['Review of Documented Information and Readiness of BCMS Implementation/ Changes', allNa, 'it_isms_ap_bcms_readiness'],
        ['Review of Documented Information and Readiness of IT-SMS Implementation/ Changes', allNa, 'it_isms_ap_itsms_readiness'],
        ['Review of Documented Information and Readiness of AIMS Implementation/ Changes', allNa, 'it_isms_ap_aims_readiness'],
        ['ISMS/PIMS Questionnaire (B072)', allTick, 'it_isms_ap_b072'],
        ['(B093) BCMS Questionnaire', allNa, 'it_isms_ap_b093'],
        ['(B094) IT-SMS Questionnaire', allNa, 'it_isms_ap_b094'],
        ['B072-AI Additional Questionnaire', allNa, 'it_isms_ap_b072_ai'],
        ['(B092) Remote Audit Questionnaire', allNa, 'it_isms_ap_b092'],
        ['Context of the organization', allTick, 'it_isms_ap_context'],
        ['Leadership and commitment/ Policies', allTick, 'it_isms_ap_leadership'],
        ['Roles, responsibilities and authorities', allTick, 'it_isms_ap_roles'],
        ['Client core activities', allTick, 'it_isms_ap_core_activities'],
        ['Nonconformity and corrective action', allTick, 'it_isms_ap_nc_ca'],
        ['Continual improvement', allTick, 'it_isms_ap_continual_imp'],
        ['A.5 Organizational Controls (ISMS Specific)', allTick, 'it_isms_ap_a5'],
        ['A.6 People Controls (ISMS Specific)', allTick, 'it_isms_ap_a6'],
        ['A.7 Physical Controls (ISMS Specific)', allTick, 'it_isms_ap_a7'],
        ['A.8 Technological Controls (ISMS Specific)', allTick, 'it_isms_ap_a8'],
        ['<strong>(PIMS Specific) *</strong>', allBlank, 'it_isms_ap_pims_specific_heading'],
        ['Clause 4', allTick, 'it_isms_ap_clause4'],
        ['Clause 5', allTick, 'it_isms_ap_clause5'],
        ['Clause 6', allTick, 'it_isms_ap_clause6'],
        ['Clause 7', stg1Na, 'it_isms_ap_clause7'],
        ['Clause 8', stg1Na, 'it_isms_ap_clause8'],
        ['HR Related Processes/interview of Personnel/ Training records', allTick, 'it_isms_ap_hr'],
        ['Communication', allTick, 'it_isms_ap_comm'],
        ['Requirements for Products and Services (Customer Related Processes) (QMS Specific)', allTick, 'it_isms_ap_qms_req_prod'],
        ['Procurement and supplier evaluation (QMS Specific)', allTick, 'it_isms_ap_qms_procurement'],
        ['Control of Externally Provided Processes, Products and Services (Supplier, Storage & Delivery Related) and Outsource processes (QMS Specific)', allTick, 'it_isms_ap_qms_control_ext'],
        ['Production and/or Service Provision (QMS Specific)', allTick, 'it_isms_ap_qms_prod_service'],
        ['Design and development (QMS Specific)', allTick, 'it_isms_ap_qms_design'],
        ['Verification and validation of products (QMS Specific)', allTick, 'it_isms_ap_qms_verif'],
        ['Identification of Traceability and mock recall of the products and services (QMS Specific)', allTick, 'it_isms_ap_qms_traceability'],
        ['Inspection Records /Calibration and Maintenance Record (QMS Specific)', allTick, 'it_isms_ap_qms_inspection'],
        ['Business impact analysis and risk assessment (BCMS Specific)', allTick, 'it_isms_ap_bcms_bia'],
        ['Business continuity strategies and solutions (BCMS Specific)', allTick, 'it_isms_ap_bcms_bcs'],
        ['Business continuity plans and procedures (BCMS Specific)', allTick, 'it_isms_ap_bcms_bcp'],
        ['Exercise Programme (BCMS Specific)', allTick, 'it_isms_ap_bcms_exercise'],
        ['Evaluation of business continuity documentation and capabilities (BCMS Specific)', allTick, 'it_isms_ap_bcms_eval'],
        ['Service portfolio (IT-SMS Specific)', allTick, 'it_isms_ap_itsms_portfolio'],
        ['Relationship and agreement (IT-SMS Specific)', allTick, 'it_isms_ap_itsms_relationship'],
        ['Supply and demand (IT-SMS Specific)', allTick, 'it_isms_ap_itsms_supply'],
        ['Service design, build and transition (IT-SMS Specific)', allTick, 'it_isms_ap_itsms_design'],
        ['Resolution and fulfilment (IT-SMS Specific)', allTick, 'it_isms_ap_itsms_resolution'],
        ['Service assurance (IT-SMS Specific)', allTick, 'it_isms_ap_itsms_assurance'],
        ['Service reporting (IT-SMS Specific)', allTick, 'it_isms_ap_itsms_reporting'],
        ['Incident management (IT-SMS Specific)', allTick, 'it_isms_ap_itsms_incident'],
        ['Supplier management (IT-SMS Specific)', allTick, 'it_isms_ap_itsms_supplier'],
        ['<strong>Sampling Accuracy</strong>', allBlank, 'it_isms_ap_sampling_heading'],
        ['a) locations, e.g. site sizes or use of temporary sites which are covered by the SMS but are not in the scope of certification', allTick, 'it_isms_ap_samp_loc'],
        ['b) services', allTick, 'it_isms_ap_samp_services'],
        ['c) customers', allTick, 'it_isms_ap_samp_customers'],
        ['d) other parties (internal groups, suppliers, customers acting as a supplier) involved in the provision of services', allTick, 'it_isms_ap_samp_parties'],
        ['e) languages', allTick, 'it_isms_ap_samp_languages'],
        ['f) consistency of approach across all shifts', allTick, 'it_isms_ap_samp_consistency'],
        ['g) local variations of the SMS', allTick, 'it_isms_ap_samp_local_var'],
        ['h) legal and regulatory requirements (IT-SMS Specific)', allTick, 'it_isms_ap_samp_legal'],
        ['AI risk assessment', allTick, 'it_isms_ap_ai_risk_ass'],
        ['AI risk treatment', allTick, 'it_isms_ap_ai_risk_treat'],
        ['AI system impact assessment', allTick, 'it_isms_ap_ai_impact'],
        ['AI policy', allTick, 'it_isms_ap_ai_policy'],
        ['AI objectives and planning to achieve them', allTick, 'it_isms_ap_ai_obj'],
        ['Service level management (IT-SMS Specific)', allTick, 'it_isms_ap_itsms_service_level'],
        ['Use of Logo / Marks Others', ['NA', 'NA', tick, tick, tick], 'it_isms_ap_logo_others'],
        ['Management system at temporary sites (if applicable)', allNa, 'it_isms_ap_temp_sites'],
        ['Multiple Sites (if applicable)', allTick, 'it_isms_ap_multiple_sites'],
        ['Internal Audit', allTick, 'it_isms_ap_internal_audit'],
        ['Management Review', allTick, 'it_isms_ap_management_review'],
        ['Re-Audit', allTick, 'it_isms_ap_reaudit'],
        ['Use of BSCIC Logo & Accreditation Symbols', ['NA', 'NA', tick, tick, tick], 'it_isms_ap_bscic_logo'],
        ['Review of Documented Info. & Changes', ['NA', 'NA', tick, tick, tick], 'it_isms_ap_documented_info_changes'],
        ['Results of previous audits such as findings Review of Closure evidence of Nonconformities / Observations / Opportunities for Further Improvement raised during last visit', ['NA', '04 OFIs, 01 Observation', '02 OFIs, 02 NCs', '04 NCs', ''], 'it_isms_ap_previous_audits']
      ];

      const rowsHtml = rows.map(function (row, index) {
        const vals = row[1];
        const hasTickValues = vals.some(function (value) { return value === tick; });
        
        let html = '<tr>';
        if (index === 0) {
           html += '<td rowspan="' + rows.length + '" class="text-center align-middle fw-bold" style="width: 50px; writing-mode: vertical-rl; transform: rotate(180deg);">Functions/Processes/Activities</td>';
        }
        html += '<td class="text-start">' + row[0] + '</td>';
        
        html += vals.map(function (value, idx) {
           return '<td' + (hasTickValues && value !== 'NA' && value !== '' ? ' class="b012-tick-cell"' : '') + '>' + itIsmsAppendixBInput(row[2] + '_' + idx, value, hasTickValues && value !== 'NA' && value !== '') + '</td>';
        }).join('');
        
        html += '</tr>';
        return html;
      }).join('');

      block.innerHTML =
        '<div class="text-center fw-bold mb-2 fs-5">APPENDIX B - B012<br>AUDIT PROGRAMME</div>' +
        '<table class="table table-bordered align-middle text-center mb-4 it-isms-appendix-b-table">' +
        '<thead>' +
        '<tr class="it-isms-org-row"><th colspan="7"><div class="d-flex align-items-center"><label class="mb-0 text-start fw-bold">Organization Name:</label><input type="text" name="it_isms_ap_org_name" class="form-control form-control-sm ms-2"></div></th></tr>' +
        '<tr class="it-isms-stage-row"><th colspan="2"></th><th>Stage 1 (PRA)</th><th>Stage 2 (RA)</th><th>SA1</th><th>SA2</th><th>REA</th></tr>' +
        '</thead>' +
        '<tbody>' +
        '<tr><td colspan="2" class="text-start ps-3 fw-bold">Man day(s)</td>' +
        ['2.00', '04', '02', '02', '04'].map(function(v, i) { return '<td>' + itIsmsAppendixBInput('it_isms_ap_md_' + i, v) + '</td>'; }).join('') + '</tr>' +
        '<tr><td colspan="2" class="text-start ps-3 fw-bold">MM / YYYY</td>' +
        ['02/24', '02/24', '02/25', '02/26', '12/26'].map(function(v, i) { return '<td>' + itIsmsAppendixBInput('it_isms_ap_my_' + i, v) + '</td>'; }).join('') + '</tr>' +
        rowsHtml +
        '<tr><td colspan="2" class="text-start align-middle"><strong>Reaffirmation Status</strong> <br><span class="small">(Please re-affirm that the selected areas / processes/ functions were adequately audited during this audit and changes if any are listed in below column) including any recommended / unresolved results of previous audits</span></td>' +
        ['NIL', 'NIL', 'NIL', 'NIL', 'NIL'].map(function (value, idx) { return '<td><textarea name="it_isms_ap_reaffirm_' + idx + '" class="form-control form-control-sm border-0 b012-tick-cell-input" rows="5">' + value + '</textarea></td>'; }).join('') + '</tr>' +
        '<tr><td colspan="2" class="text-start fw-bold align-middle">Changes/Addition of functions/ Processes/Activities (if any)</td>' +
        ['NA', 'NA', 'NA', 'NA', ''].map(function (value, idx) { return '<td><textarea name="it_isms_ap_changes_' + idx + '" class="form-control form-control-sm border-0 b012-tick-cell-input" rows="3">' + value + '</textarea></td>'; }).join('') + '</tr>' +
        '<tr><td rowspan="2" colspan="2" class="text-start align-middle fw-bold">Only to be filled by BSCIC HQ Compliance Dept.</td><td colspan="5" class="text-start">Review Date: <input type="date" name="it_isms_ap_review_date" class="form-control form-control-sm d-inline-block w-auto ms-2 border-0"></td></tr>' +
        '<tr><td colspan="5" class="text-start">Certification Decision: <input type="text" name="it_isms_ap_decision" class="form-control form-control-sm d-inline-block border-0 ms-2" style="width: 80%;"></td></tr>' +
        '</tbody></table>' +
        '<div class="fw-bold mt-2">Note: Controls are Not Applicable during Stage-1 Audit.</div>';
      block.dataset.rendered = '1';
      initialiseAppendixBTickCells(block);
    }

    function configureAppendixBMode(stdType) {
      const foodMode = isFoodSchemeType(stdType);
      const mdqmsMode = isMDQMSStandardType(stdType);
      const mdrMode = isMDRStandardType(stdType);
      const itMode = isITStandardType(stdType);
      const ismsMode = isITISMSStandardType(stdType);
      const container = document.getElementById('appendix_b_container');
      const title = document.getElementById('appendix_b_title');
      if (!container) return;
      if (mdrMode) {
        renderMDQMSAppendixBTable(false);
        renderMDRAppendixBTable(true);
      } else {
        renderMDRAppendixBTable(false);
        renderMDQMSAppendixBTable(mdqmsMode);
      }
      applyITAppendixBAuditLabels(itMode);
      if (mdrMode) {
        applyAppendixBNotesMode(false);
        applyMDRAppendixBNotesMode(true);
      } else {
        applyMDRAppendixBNotesMode(false);
        applyAppendixBNotesMode(mdqmsMode);
      }
      container.classList.toggle('appendix-b-food-mode', foodMode);
      container.classList.toggle('appendix-b-mdr-mode', mdrMode);
      if (title) {
        title.textContent = foodMode || mdqmsMode || mdrMode ? 'APPENDIX B - B012 AUDIT PROGRAMME' : 'APPENDIX B: Audit Programme';
      }
      container.querySelectorAll('[data-food-html][data-qeo-html]').forEach(function (label) {
        if (mdrMode && label.dataset.qeoHtml) {
          label.innerHTML = label.dataset.qeoHtml
            .replace('Stage 1<br>(PRA)', 'Forth Schedule<br>(TRA)')
            .replace('Stage 2<br>(RA)', 'Fifth Schedule<br>(OA)')
            .replace('SA 1', '')
            .replace('SA 2', '')
            .replace('REA', '');
          return;
        }
        label.innerHTML = foodMode ? label.dataset.foodHtml : label.dataset.qeoHtml;
      });
      if (foodMode) renderFoodAppendixBTable();
      if (ismsMode) renderITISMSAppendixBTable();
      container.querySelectorAll('.appendix-b-table, #qeo_appendix_b_checklist_table, #qeo_appendix_b_final_table, .qeo-appendix-b-only.mt-3').forEach(function (block) {
        if (block.id === 'qeo_appendix_b_checklist_table') {
          block.style.display = ismsMode ? 'none' : '';
          return;
        }
        block.style.display = (ismsMode || mdrMode) ? 'none' : '';
      });
      const ismsBlock = document.getElementById('it_isms_appendix_b_block');
      if (ismsBlock) ismsBlock.style.display = ismsMode ? '' : 'none';
      initialiseAppendixBTickCells(container);
      attachAppendixBTickHandlers();
    }

    function getPastPerformanceRows(stdType) {
      if (isMDRStandardType(stdType)) return MDR_APPENDIX_C_ROWS;
      return isFoodSchemeType(stdType) ? FOOD_PAST_PERF_ROWS : PAST_PERF_ROWS;
    }

    function renderPastPerformanceRows(stdType) {
      const tbody = document.getElementById('past_performance_tbody');
      if (!tbody) return;

      const existingRemarks = Array.from(tbody.querySelectorAll('textarea[name^="pp_remark_"]'))
        .map(function (field) { return field.value; });
      const rows = getPastPerformanceRows(stdType);

      tbody.innerHTML = rows.map(function (row, i) {
        const remark = escapeHtml(existingRemarks[i] || '');
        return '<tr>' +
          '<td class="b012-fs08-fw600">' + row + '</td>' +
          '<td><textarea class="form-control" name="pp_remark_' + i + '">' + remark + '</textarea></td>' +
          '</tr>';
      }).join('');
    }

    function renderMDRAppendixC(mdrMode) {
      const container = document.getElementById('appendix_c_container');
      if (!container) return;

      const tableWrap = container.querySelector('.table-responsive');
      let mdrBlock = document.getElementById('mdr_appendix_c_block');

      if (!mdrMode) {
        if (tableWrap) tableWrap.style.display = '';
        if (mdrBlock) mdrBlock.remove();
        return;
      }

      if (tableWrap) tableWrap.style.display = 'none';
      if (!mdrBlock) {
        mdrBlock = document.createElement('div');
        mdrBlock.id = 'mdr_appendix_c_block';
        mdrBlock.className = 'b012-mdr-appendix-c-block';
        container.appendChild(mdrBlock);
      }

      mdrBlock.innerHTML =
        '<div class="b012-mdr-appendix-c-center">List of Medical Device as Per Medical Device Rules 2017</div>' +
        '<div class="b012-mdr-appendix-c-heading">List of Medical Device as Per Medical Device Rules 2017</div>' +
        '<p class="b012-mdr-appendix-c-text">For this information, Please find attached B001 in Email.</p>' +
        '<p class="b012-mdr-appendix-c-note"><strong><em>NOTE: If Your products are already CE marked, please send copy of the EC Certificate for reference</em></strong></p>' +
        '<div class="b012-mdr-appendix-c-upload-grid">' +
          '<label class="b012-mdr-appendix-c-upload"><span class="b012-mdr-appendix-c-upload-title"><span>EC Certificate</span><span>Upload 1</span></span><input type="file" class="form-control" name="mdr_ec_certificate_1" accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"><span class="b012-mdr-appendix-c-file-name" data-upload-preview="mdr_ec_certificate_1">No file selected</span><span class="b012-mdr-appendix-c-saved" data-saved-upload="mdr_ec_certificate_1"></span></label>' +
          '<label class="b012-mdr-appendix-c-upload"><span class="b012-mdr-appendix-c-upload-title"><span>EC Certificate</span><span>Upload 2</span></span><input type="file" class="form-control" name="mdr_ec_certificate_2" accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"><span class="b012-mdr-appendix-c-file-name" data-upload-preview="mdr_ec_certificate_2">No file selected</span><span class="b012-mdr-appendix-c-saved" data-saved-upload="mdr_ec_certificate_2"></span></label>' +
        '</div>';
      attachMDRAppendixCUploadPreview(mdrBlock);
      renderMDRAppendixCSavedUploads(window.B012_MDR_EC_CERTIFICATES || {});
    }

    function renderMDRAppendixCSavedUploads(files) {
      const fileMap = files || {};
      document.querySelectorAll('[data-saved-upload]').forEach(function (slot) {
        const key = slot.getAttribute('data-saved-upload');
        const file = fileMap[key] || {};
        const name = file.name || '';
        const url = file.url || '';
        if (name && url) {
          slot.innerHTML = '<span>Saved file: </span><a href="' + escapeHtml(url) + '" target="_blank" rel="noopener">' + escapeHtml(name) + '</a>';
          slot.style.display = '';
        } else if (name) {
          slot.textContent = 'Saved file: ' + name;
          slot.style.display = '';
        } else {
          slot.innerHTML = '';
          slot.style.display = 'none';
        }
      });
    }

    function attachMDRAppendixCUploadPreview(scope) {
      (scope || document).querySelectorAll('input[type="file"][name^="mdr_ec_certificate_"]').forEach(function (input) {
        if (input._b012MDRUploadPreviewAttached) return;
        input._b012MDRUploadPreviewAttached = true;
        input.addEventListener('change', function () {
          const preview = input.closest('.b012-mdr-appendix-c-upload')?.querySelector('[data-upload-preview]');
          if (!preview) return;
          const fileNames = Array.from(input.files || []).map(function (file) { return file.name; });
          preview.textContent = fileNames.length ? 'Selected: ' + fileNames.join(', ') : 'No file selected';
          preview.classList.toggle('has-file', fileNames.length > 0);
        });
      });
    }

    function configureAppendixCMode(stdType) {
      const foodMode = isFoodSchemeType(stdType);
      const mdrMode = isMDRStandardType(stdType);
      const container = document.getElementById('appendix_c_container');
      const title = document.getElementById('appendix_c_title');
      if (container) container.classList.toggle('appendix-c-food-mode', foodMode);
      if (container) container.classList.toggle('appendix-c-mdr-mode', mdrMode);
      if (title) {
        title.innerHTML = foodMode
          ? '<span class="appendix-c-main-title">APPENDIX C - B012</span><span class="appendix-c-sub-title">Review of Past Performance of the Previous Cycle</span><span class="appendix-c-note-title">(Only for Re-Certification)</span>'
          : mdrMode
            ? '<span class="appendix-c-main-title">APPENDIX C - B012</span><span class="appendix-c-sub-title">LIST OF MEDICAL DEVICES</span>'
          : 'APPENDIX C: Review of Past Performance (Re-Certification Only)';
      }
      renderPastPerformanceRows(stdType);
      renderMDRAppendixC(mdrMode);
    }

    function configureAppendixDMode(stdType) {
      const container = document.getElementById('appendix_d_container');
      if (container) container.style.display = isMDRStandardType(stdType) ? 'none' : '';
    }

    /** Look up IAF mandays given standard name, personnel count, complexity */
    function getIAFValue(stdName, personnel, complexity) {
      if (textMatchesFoodScheme(stdName)) {
        return 2.5;
      }
      let type = 'QMS';
      if (stdName.includes('14001')) type = 'EMS';
      if (stdName.includes('45001')) type = 'OHSMS';

      const table = IAF_DATA[type] || IAF_DATA.QMS;
      const row = table.find(r => personnel <= r.max) || table[table.length - 1];

      if (type === 'QMS') return row.days;
      let compKey = complexity || 'Med';
      if (compKey === 'Medium') compKey = 'Med';
      return row[compKey] || row['Med'] || 0;
    }

    /** Map standard name string → justification column key */
    function getInternalKey(stdName) {
      const s = stdName.toLowerCase();
      if (s.includes('13485') || s.includes('mdqms') || s.includes('md-qms') || s.includes('medical device')) return 'mdqms';
      if (s.includes('9001')) return 'qms';
      if (s.includes('14001')) return 'ems';
      if (s.includes('45001')) return 'ohsms';
      if (s.includes('50001')) return 'enms';
      if (s.includes('haccp')) return 'haccp';
      if (s.includes('fssc')) return 'fssc';
      if (s.includes('22000') || s.includes('fsms') || s.includes('food')) return 'fsms';
      if (s.includes('22301') || s.includes('bcms')) return 'bcms';
      if (s.includes('27001') || s.includes('isms') || s.includes('27701') || s.includes('pims')) return 'isms';
      return 'qms';
    }

    // ----------------------------------------------------------------
    // INITIALISATION
    // ----------------------------------------------------------------

    document.addEventListener('DOMContentLoaded', function () {
      initDropdowns();
      initAppendices();
      captureJustificationDefaults();
      configureJustificationTables(getCurrentStandardType());
      configureSection19Table(getCurrentStandardType());
      attachMDQMSAppendixReductionListeners();
      attachMDQMSAppendixIncreaseListeners();
      attachFoodMandayNoteListeners();
      attachMDRCalculators();
      attachITMandayListeners();
      setReviewAtHoFixedName();

      document.getElementById('standard_type').addEventListener('change', handleSelectionChange);
      document.getElementById('lead_id').addEventListener('change', function () {
        document.getElementById('standard_type').value = '';
        jQuery('#standard_type').trigger('change.select2');
        handleSelectionChange();
      });

      document.getElementById('b012_save').addEventListener('click', handleFormSave);

      // Live reviewer tech string update
      document.addEventListener('input', function (e) {
        if (['iaf_code_technical_area', 'nace_02_code', 'process_complexity'].includes(e.target.name)) {
          updateReviewerTechnicalString();
          if (e.target.name === 'iaf_code_technical_area') updateFoodMandayCategory();
        }
      });

      // Complexity change → re-render manday summary
      document.getElementById('process_complexity_input').addEventListener('change', function () {
        const selectedLead = getSelectedLead();
        if (selectedLead) renderMandaySummary(selectedLead);
      });
    });

    // ----------------------------------------------------------------
    // DROPDOWN POPULATION
    // ----------------------------------------------------------------

    function initDropdowns() {
      const leadDropdown = document.getElementById('lead_id');
      allLeads.forEach(function (lead) {
        const opt = document.createElement('option');
        opt.value = lead.lead_id;
        opt.textContent = lead.lead_name;
        leadDropdown.appendChild(opt);
      });

      const contractSel = document.getElementById('contract_reviewer');
      const techSel = document.getElementById('technical_reviewer');
      const mgrSel = document.getElementById('manager_reviewer');

      if (contractSel && techSel && mgrSel) {
        providers.forEach(function (p) {
          const makeOpt = function (sel) {
            const o = document.createElement('option');
            o.value = p.full_name + '|' + p.email;
            o.textContent = p.full_name;
            sel.appendChild(o);
          };
          if (Array.isArray(p.role)) {
            if (p.role.includes(11)) makeOpt(contractSel);
            if (p.role.includes(10)) makeOpt(techSel);
            if (!p.role.includes(10) && !p.role.includes(11)) makeOpt(mgrSel);
          } else {
            makeOpt(mgrSel);
          }
        });
      }
    }

    // ----------------------------------------------------------------
    // SELECTION CHANGE HANDLER
    // ----------------------------------------------------------------

    async function handleSelectionChange() {
      resetB012Form(); 
      const selectedLeadId = document.getElementById('lead_id').value;
      const selectedStd = String(document.getElementById('standard_type').value || '').toLowerCase();

      setElementVisible('#iso_fields', isFullReviewStandardType(selectedStd), 'block');
      setElementVisible('#table_mdr', false);
      setElementVisible('#table_it', isITStandardType(selectedStd), 'block');
      setElementVisible('#ai-action-bar', !!selectedStd, 'block');
      configureJustificationTables(selectedStd);
      applyStandardTypeMode(selectedStd);

      if (!selectedLeadId || !selectedStd) return;

      const selectedLead = await getSelectedLeadContext(selectedLeadId);
      if (!selectedLead) return;
      if (
        document.getElementById('lead_id').value !== selectedLeadId ||
        String(document.getElementById('standard_type').value || '').toLowerCase() !== selectedStd
      ) return;

      const b001 = getB001Content(selectedLead, selectedStd);

      if (isFullReviewStandardType(selectedStd)) {
        populateIsoFields(selectedLead, b001);
        applyMDRStandardRegulationValue(isMDRStandardType(selectedStd));
        populateReviewAndVerification(selectedLead);
      } else if (selectedStd === 'it') {
        populateITFields(selectedLead, b001);
      }
    }

    function getLeadOption(leadId) {
      return allLeads.find(function (l) { return l.lead_id == leadId; }) || null;
    }

    function getSelectedLead() {
      const leadId = document.getElementById('lead_id').value;
      return leadContextCache[String(leadId)] || getLeadOption(leadId);
    }

    function updateLeadContextCache(lead) {
      if (!lead || !lead.lead_id) return;
      const key = String(lead.lead_id);
      leadContextCache[key] = lead;

      const existingIndex = allLeads.findIndex(function (item) { return item.lead_id == lead.lead_id; });
      if (existingIndex >= 0) {
        allLeads[existingIndex] = Object.assign({}, allLeads[existingIndex], lead);
      } else {
        allLeads.push(lead);
      }
    }

    async function getSelectedLeadContext(leadId) {
      const key = String(leadId || '');
      if (!key) return null;
      if (leadContextCache[key]) return leadContextCache[key];

      const tbody = document.getElementById('standard_status_table_body');
      if (tbody) {
        tbody.innerHTML = '<tr><td colspan="3" class="text-center text-muted">Loading selected lead details...</td></tr>';
      }

      try {
        const response = await fetch(B012_LEAD_CONTEXT_URL + '?lead_id=' + encodeURIComponent(key), {
          headers: { 'X-Requested-With': 'XMLHttpRequest' },
          credentials: 'same-origin'
        });
        const payload = await response.json();
        if (!response.ok || !payload.success || !payload.lead) {
          throw new Error(payload.message || 'Unable to load selected lead details.');
        }

        updateLeadContextCache(payload.lead);
        return payload.lead;
      } catch (error) {
        if (typeof Swal !== 'undefined') {
          Swal.fire('Lead Data Error', error.message || 'Unable to load selected lead details.', 'error');
        } else {
          alert(error.message || 'Unable to load selected lead details.');
        }
        return null;
      }
    }

    // ----------------------------------------------------------------
    // ISO FORM POPULATION
    // ----------------------------------------------------------------

    function getCompanyCode(companyName) {
        if (!companyName) return '';
        return companyName
            .trim()
            .split(/\s+/)
            .slice(0, 3)
            .map(word => word.charAt(0).toUpperCase())
            .join('');
    }

    function applyAuditProgrammeScheduleDefaults() {
      const companyName = document.querySelector('[name="ap_org_name"]')?.value ||
        document.querySelector('[name="company_name"]')?.value || '';
      const companyCode = getCompanyCode(companyName);
      const now = new Date();
      const currentMonth = now.getMonth() + 1;
      const currentYear = now.getFullYear();

      function setByName(name, value) {
        const el = document.querySelector('[name="' + name + '"]');
        if (el) el.value = value;
      }

      function formatRef(type, month, year) {
        return `${companyCode}/${type}/${String(month).padStart(2, '0')}/${String(year).slice(-2)}`;
      }

      function formatRef1(month, year) {
        return `${String(month).padStart(2, '0')}/${String(year).slice(-2)}`;
      }

      setByName('ap_arn_pra', formatRef('PRA', currentMonth, currentYear));
      setByName('ap_arn_ra', formatRef('RA', currentMonth, currentYear));
      setByName('ap_my_pra', formatRef1(currentMonth, currentYear));
      setByName('ap_my_ra', formatRef1(currentMonth, currentYear));
      setByName('ap_arn_sa1', formatRef('SA1', currentMonth, currentYear + 1));
      setByName('ap_my_sa1', formatRef1(currentMonth, currentYear + 1));
      setByName('ap_arn_sa2', formatRef('SA2', currentMonth, currentYear + 2));
      setByName('ap_my_sa2', formatRef1(currentMonth, currentYear + 2));

      const reaDate = new Date(currentYear + 3, currentMonth - 1);
      reaDate.setMonth(reaDate.getMonth() - 2);
      setByName('ap_arn_rea', formatRef('REA', reaDate.getMonth() + 1, reaDate.getFullYear()));
      setByName('ap_my_rea', formatRef1(reaDate.getMonth() + 1, reaDate.getFullYear()));

      applyCycleToArnFields();
    }

    function populateIsoFields(lead, b001) {
      const selectedStdType = getCurrentStandardType();
      const b001Base = getB001BaseContent(lead, b001, selectedStdType);
      const answers = b001.header?.Answers || {};

      // Header
      setValue('company_name', answers.Key3 || lead.lead_name || '', true);
      setValue('ap_org_name', answers.Key3 || lead.lead_name || '', true);

      applyAuditProgrammeScheduleDefaults();
      const appendixAVisibility = getAppendixAVisibilityFromB001(b001Base, selectedStdType);
      setAppendixAVisible(isITStandardType(selectedStdType) ? true : appendixAVisibility);
      if (appendixAVisibility.showTemporaryCount) {
        populateAppendixATemporarySiteCount(b001Base);
      }
      if (appendixAVisibility.showMultisiteCount) {
        populateAppendixAMultisiteCount(b001Base);
        populateAppendixAMultisiteDetails(lead, b001Base);
      }
      setValue('client_permanent_no', b001.temp_number || '', true);
      const standardNames = getStandardNamesForType(lead, selectedStdType, b001);
      const standardText = standardNames.join(', ') || (isITStandardType(selectedStdType) ? getITStandardConfig(selectedStdType).standardFallback : '');
      setValue('management_standard', standardText, true);
      updateFoodSchemeReference(selectedStdType, standardNames, { force: true });
      setValue('standard', standardText, true);
      setValue('acknowledge', getAcknowledgeStatus(lead, selectedStdType), true);
      renderStandardStatusTable(lead, selectedStdType);

      renderHeaderLocationField(
        isMDRStandardType(selectedStdType) ? getB001FullAddress(b001Base, answers, lead) : (answers.Key6 || ''),
        isMDRStandardType(selectedStdType)
      );

      setValue('scope', answers.Key5 || '', true);

      // Contract review auto-fills
      setValue('outsourced_process', answers.Key20 || 'NA', true);
      const b001TotalPersonnel = extractNumericText(getB001HeaderAnswerByQuestion(b001Base, ['Total No. of Personnel']));
      const b001TotalShifts = getB001HeaderAnswerByQuestion(b001Base, ['Total No. of Shifts']);
      const noOfEmployeesInput = document.querySelector('[name="no_of_employees"]');
      if (noOfEmployeesInput) {
        if (b001TotalPersonnel !== '') {
          noOfEmployeesInput.value = b001TotalPersonnel;
          noOfEmployeesInput.dataset.fromB001Total = 'true';
        } else {
          delete noOfEmployeesInput.dataset.fromB001Total;
        }
      }
      const legacyShiftValue = normalizeB001QuestionText(b001Base.header?.Questions?.Key21).includes('shift')
        ? b001Base.header?.Answers?.Key21
        : '';
      setValue('shifts_code', b001TotalShifts || legacyShiftValue || 'G', true);
      setValue('statutory_requirements', answers.Key34 || 'NA', true);
      setValue('non_applicable_requirements', answers.Key40 || 'NA', true);

      // Section 17: Personnel Table
      populatePersonnelTable(answers.Key50);
      // Section 20: Integration rating
      const b001IntegrationTotal = getB001Annex1IntegrationTotal(b001Base) || getB001Annex1IntegrationTotal(b001);
      if (b001IntegrationTotal !== '') {
        setValue('ref_b001_questionaire_rating', b001IntegrationTotal, true);
      }
      const key1Data = answers.Key1 || [];
    const accreditationList = [...new Set(key1Data.map(item => item.Accreditation).flat())].join(', ');

setValue('accreditation_available', accreditationList, true);

      // Render manday summary
      renderMandaySummary(lead);
      applyStandardTypeMode(selectedStdType);
    }

    // ----------------------------------------------------------------
    // PERSONNEL TABLE
    // ----------------------------------------------------------------

    function populatePersonnelTable(key50Data) {
      renderEffectivePersonnelTableStructure(true);
      const tbody = document.getElementById('personnel_tbody');
      tbody.innerHTML = '';
      if (isITISMSStandardType()) {
        const totalPersonnel = parseFloat(document.querySelector('[name="no_of_employees"]')?.value || 0) || 0;
        tbody.innerHTML =
          '<tr>' +
          '<td style="width:42px;" class="text-center fw-bold">16.</td>' +
          '<td class="text-start">No. of Effective Personnel involved in Scope of ISMS<br>No. of Effective Personnel involved in Scope of PIMS</td>' +
          '<td><input type="number" step="0.01" class="form-control text-center personnel-actual" name="it_isms_effective_personnel" value="' + (totalPersonnel ? totalPersonnel.toFixed(2) : '') + '"></td>' +
          '<td style="display:none;"><input type="number" class="personnel-conv" value="0"></td>' +
          '</tr>';
        tbody.querySelectorAll('.personnel-actual, .personnel-conv').forEach(function (inp) {
          inp.addEventListener('input', calculatePersonnelTotals);
        });
        return;
      }
      const b001Personnel = (key50Data && key50Data.length > 0) ? key50Data[0] : {};
      const personnelMaster = isFoodSchemeType() ? FOOD_PERSONNEL_MASTER : (isMDQMSStandardType() ? MDQMS_PERSONNEL_MASTER : PERSONNEL_MASTER);

      personnelMaster.forEach(function (item) {
        const val = getPersonnelSourceValue(b001Personnel, item.key);
        const conversionVal = val * (item.factor !== undefined ? item.factor : 1);

        const tr = document.createElement('tr');
        tr.innerHTML =
          '<td class="b012-text-start-fs-085">' + item.label + '</td>' +
          '<td><input type="number" class="form-control form-control-sm text-center personnel-actual" value="' + val.toFixed(2) + '" step="0.01"></td>' +
          '<td><input type="number" class="form-control form-control-sm text-center personnel-conv" value="' + conversionVal.toFixed(2) + '" step="0.01"></td>';
        tbody.appendChild(tr);
      });

      // Attach change listeners to newly created rows
      tbody.querySelectorAll('.personnel-actual, .personnel-conv').forEach(function (inp) {
        inp.addEventListener('input', calculatePersonnelTotals);
      });

      calculatePersonnelTotals();
    }

    function getPersonnelSourceValue(source, keys) {
      if (!source) return 0;
      const keyList = Array.isArray(keys) ? keys : [keys];
      return keyList.reduce(function (total, key) {
        return total + (parseFloat(source[key] || 0) || 0);
      }, 0);
    }

    function renderEffectivePersonnelTableStructure(resetTotals) {
      const table = document.getElementById('effective_personnel_table');
      if (!table) return;
      const thead = table.querySelector('thead');
      const tfoot = table.querySelector('tfoot');
      const foodMode = isFoodSchemeType();
      const mdqmsMode = isMDQMSStandardType();
      if (isITISMSStandardType()) {
        if (thead) thead.innerHTML = '';
        if (tfoot) tfoot.innerHTML = '';
        return;
      }
      const compactPersonnelMode = foodMode || mdqmsMode;
      const actualTotal = resetTotals ? '0.00' : (document.getElementById('total_actual_personnel')?.textContent || '0.00');
      const conversionTotal = resetTotals ? '0.00' : (document.getElementById('total_conversion_personnel')?.textContent || '0.00');

      if (thead) {
        thead.innerHTML = compactPersonnelMode
          ? '<tr class="bg-light"><th rowspan="2" class="b012-w50-text-start">No. of Effective Personnel</th><th colspan="2">No. of Employees Conversion</th></tr><tr class="bg-light"><th>Actual</th><th>Conversion</th></tr>'
          : '<tr class="bg-light"><th class="b012-w50-text-start">Personnel Type</th><th>Actual</th><th>Conversion</th></tr>';
      }

      if (tfoot) {
        tfoot.innerHTML =
          '<tr>' +
          '<td class="b012-text-start">Total Employees for Calculation</td>' +
          '<td id="total_actual_personnel">' + actualTotal + '</td>' +
          '<td id="total_conversion_personnel">' + conversionTotal + '</td>' +
          '</tr>';
      }
    }

    function calculatePersonnelTotals(rerenderSummary = true) {
      let totalActual = 0;
      let totalConv = 0;

      document.querySelectorAll('.personnel-actual').forEach(function (inp) { totalActual += parseFloat(inp.value || 0); });
      document.querySelectorAll('.personnel-conv').forEach(function (inp) { totalConv += parseFloat(inp.value || 0); });

      const tA = document.getElementById('total_actual_personnel');
      const tC = document.getElementById('total_conversion_personnel');
      if (tA) tA.textContent = totalActual.toFixed(2);
      if (tC) tC.textContent = totalConv.toFixed(2);

      const empInput = document.querySelector('[name="no_of_employees"]');
      if (empInput && empInput.dataset.fromB001Total !== 'true') {
        empInput.value = Math.round(totalActual);
      }

      const lead = getSelectedLead();
      if (rerenderSummary && lead) renderMandaySummary(lead);
    }

    // ----------------------------------------------------------------
    // IT FORM POPULATION
    // ----------------------------------------------------------------

    function calculateITMandayTotal() {
      const baseNames = ['it_pra_mandays', 'it_ra_mandays', 'it_sa_mandays', 'it_rea_mandays'];
      const pimsNames = ['it_pims_pra_mandays', 'it_pims_ra_mandays', 'it_pims_sa_mandays', 'it_pims_rea_mandays'];

      const total = baseNames.concat(pimsNames).reduce(function (sum, name) {
        const field = document.querySelector('[name="' + name + '"]');
        const value = parseFloat(field?.value || 0);
        return sum + (Number.isFinite(value) ? value : 0);
      }, 0);
      const target = document.getElementById('it_total_mandays');
      if (target) target.value = total ? total.toFixed(2) : '';
    }

    function validatePIMSMandays() {
      const piiRole = document.querySelector('[name="it_isms_pii_processor_controller"]')?.value || 'NA';
      const pra = parseFloat(document.querySelector('[name="it_pims_pra_mandays"]')?.value || 0);
      const ra = parseFloat(document.querySelector('[name="it_pims_ra_mandays"]')?.value || 0);
      const totalInitial = (Number.isFinite(pra) ? pra : 0) + (Number.isFinite(ra) ? ra : 0);

      let minRequired = 0;
      const roleLower = piiRole.toLowerCase();
      if (roleLower.includes('both')) minRequired = 3.5;
      else if (roleLower.includes('controller')) minRequired = 3.0;
      else if (roleLower.includes('processor')) minRequired = 2.5;

      const raInput = document.querySelector('[name="it_pims_ra_mandays"]');
      const praInput = document.querySelector('[name="it_pims_pra_mandays"]');
      if (minRequired > 0 && totalInitial > 0 && totalInitial < minRequired) {
        [raInput, praInput].forEach(inp => {
          if (inp) {
            inp.classList.add('is-invalid');
            inp.title = 'Initial PIMS audit time (PRA+RA) must be at least ' + minRequired + ' days as per ISO 27006-2 Table B.1';
          }
        });
      } else {
        [raInput, praInput].forEach(inp => {
          if (inp) {
            inp.classList.remove('is-invalid');
            inp.title = '';
          }
        });
      }
    }

    function attachITMandayListeners() {
      document.querySelectorAll('.it-manday-input').forEach(function (input) {
        if (input.dataset.itMandayListenerAttached) return;
        input.dataset.itMandayListenerAttached = 'true';
        input.addEventListener('input', calculateITMandayTotal);
      });
    }

    function populateITFields(lead, b001) {
      const answers = b001?.header?.Answers || {};
      const base = getB001BaseContent(lead, b001, 'it');
      const baseAnswers = base?.header?.Answers || answers;
      const currentStdType = getCurrentStandardType();
      const standardNames = getStandardNamesForType(lead, currentStdType, b001);
      const standardText = standardNames.join(', ') || getITStandardConfig(currentStdType).standardFallback;
      const location = answers.Key6 || baseAnswers.Key6 || lead?.lead_obj?.state || '';

      setValue('it_company_name', answers.Key3 || baseAnswers.Key3 || lead.lead_name || '', true);
      setValue('it_client_permanent_no', b001?.temp_number || base?.temp_number || '', true);
      setValue('it_management_standard', standardText, true);
      setValue('it_location', location, true);
      setValue('it_scope', answers.Key5 || baseAnswers.Key5 || '', true);
      setValue('standard', standardText, true);
      setValue('acknowledge', getAcknowledgeStatus(lead, 'it'), true);
      renderStandardStatusTable(lead, 'it');

      const totalPersonnel = extractNumericText(getB001HeaderAnswerByQuestion(base, ['Total No. of Personnel']));
      if (totalPersonnel) setValue('it_support_staff_main', totalPersonnel, true);
      setValue('it_obligations_reviewed_remarks', answers.Key34 || baseAnswers.Key34 || '', true);
      setValue('it_scope_clear_remarks', answers.Key5 || baseAnswers.Key5 || '', true);
      attachITMandayListeners();
      calculateITMandayTotal();
    }

    function getITFormData(json) {
      const section = document.getElementById('table_it');
      if (!section) return {};
      const data = {};
      section.querySelectorAll('input[name], textarea[name], select[name]').forEach(function (field) {
        if (!field.name) return;
        if (field.type === 'checkbox') {
          const cleanName = field.name.endsWith('[]') ? field.name.slice(0, -2) : field.name;
          if (!data[cleanName]) data[cleanName] = [];
          if (field.checked) data[cleanName].push(field.value);
          return;
        }
        data[field.name] = field.value;
      });
      data.profile_rows = Array.from(section.querySelectorAll('#it_profile_table tbody tr')).map(function (row) {
        const cells = row.querySelectorAll('td');
        const inputs = row.querySelectorAll('input');
        return {
          detail: (cells[0]?.textContent || '').trim(),
          main_site: inputs[0]?.value || '',
          other_sites: inputs[1]?.value || '',
          notes: inputs[2]?.value || ''
        };
      });
      data.review_checks = Array.from(section.querySelectorAll('.b012-it-check-table tbody tr')).map(function (row) {
        const cells = row.querySelectorAll('td');
        return {
          point: (cells[0]?.textContent || '').trim(),
          decision: row.querySelector('select')?.value || '',
          remarks: row.querySelector('input')?.value || ''
        };
      });

      json.company_name = data.it_company_name || json.company_name || '';
      json.client_permanent_no = data.it_client_permanent_no || json.client_permanent_no || '';
      json.management_standard = data.it_management_standard || json.management_standard || '';
      json.location = data.it_location || json.location || '';
      json.approximate_pra_date = data.it_approximate_pra_date || json.approximate_pra_date || '';
      json.ra_date = data.it_ra_date || json.ra_date || '';
      json.scope = data.it_scope || json.scope || '';
      json.review_at_ho_by_name = data.it_reviewer || json.review_at_ho_by_name || '';
      json.review_at_ho_date = data.it_review_date || json.review_at_ho_date || '';
      json.certification_decision = data.it_final_decision || json.certification_decision || '';
      json.justification_and_calculation_notes = data.it_reviewer_notes || json.justification_and_calculation_notes || '';
      json.it_data = data;
      return data;
    }

    function applyITPrefill(data) {
      if (!data) return;
      const itData = data.it_data || data;
      Object.keys(itData).forEach(function (key) {
        const value = itData[key];
        if (Array.isArray(value)) {
          document.querySelectorAll('[name="' + key + '[]"]').forEach(function (field) {
            field.checked = value.includes(field.value);
          });
          return;
        }
        const field = document.querySelector('[name="' + key + '"]');
        if (field && value !== undefined && value !== null && typeof value !== 'object') {
          field.value = value;
        }
      });
      attachITMandayListeners();
      calculateITMandayTotal();
    }

    // ----------------------------------------------------------------
    // MDR FORM POPULATION
    // ----------------------------------------------------------------

    function populateMdrFields(lead, b001) {
      const clientNameEl = document.getElementById('client_name');
      if (clientNameEl) clientNameEl.value = lead.lead_name || '';
    }

    // ----------------------------------------------------------------
    // REVIEW & VERIFICATION (Section 22-23)
    // ----------------------------------------------------------------

    function populateReviewAndVerification(leadData) {
      const selectedStdType = getCurrentStandardType();
      const b001 = getB001Content(leadData, selectedStdType);
      const standards = getStandardNamesForType(leadData, selectedStdType, b001);
      const stdString = standards.join(', ').toUpperCase();

      let reviewerName = 'Certification Manager';
      if (isFoodSchemeType(selectedStdType)) reviewerName = FOOD_REVIEWER_NAME;
      else if (isMDQMSStandardType(selectedStdType)) reviewerName = MDQMS_REVIEWER_NAME;
      else if (stdString.match(/9001|14001|45001|50001|QMS|EMS|OHSMS|ENMS/)) reviewerName = QEO_REVIEWER_NAME;
      else if (stdString.match(/22000|FSMS/)) reviewerName = 'Sudhanshu';
      else if (stdString.match(/27001|20000|IT/)) reviewerName = 'Abhishek';
      else if (stdString.match(/13485|MDR|MDQMS/)) reviewerName = 'Amit';

      const leaderCheckbox = document.querySelector(`.leader-chk[value="${reviewerName}"]`);
      if (leaderCheckbox) {
        leaderCheckbox.checked = true;
      }
      refreshSelectionDisplay();

      const dateInput = document.getElementById('review_at_ho_date');
      if (dateInput && !dateInput.value) {
        dateInput.value = new Date().toISOString().split('T')[0];
      }
      setReviewAtHoFixedName();

      updateReviewerTechnicalString();
    }

    function updateReviewerTechnicalString() {
      const iaf = document.querySelector('[name="iaf_code_technical_area"]')?.value || '';
      const nace = document.querySelector('[name="nace_02_code"]')?.value || '';
      const complexity = document.getElementById('process_complexity_input')?.value || '';

      const parts = [];
      if (iaf) parts.push(iaf);
      if (nace) parts.push(nace);
      let techString = parts.join(' / ');
      if (complexity) techString += ' (' + complexity + ')';

      const techEl = document.getElementById('reviewer_code_complexity');
      if (techEl) techEl.value = techString;
    }

    // ----------------------------------------------------------------
    // JUSTIFICATION TABLE TOTALS (Sections 18 & 19)
    // ----------------------------------------------------------------

    function captureJustificationDefaults() {
      if (!justificationDefaultMarkup.reduction) {
        const reductionTable = document.getElementById('reduction_justifications_table');
        if (reductionTable) justificationDefaultMarkup.reduction = reductionTable.innerHTML;
      }
      if (!justificationDefaultMarkup.increase) {
        const increaseTable = document.getElementById('increase_justifications_table');
        if (increaseTable) justificationDefaultMarkup.increase = increaseTable.innerHTML;
      }
    }

    function renderFoodJustificationTable(tableId, rows, footerLabel) {
      const table = document.getElementById(tableId);
      if (!table) return;

      table.innerHTML =
        '<colgroup><col class="b012-w38px"><col><col class="b012-w11"><col class="b012-w11"><col class="b012-w11"></colgroup>' +
        '<thead><tr><th>S No.</th><th>Justifications</th>' +
        FOOD_JUSTIFICATION_KEYS.map(function (key) { return '<th>' + JUSTIFICATION_KEY_LABELS[key] + '</th>'; }).join('') +
        '</tr></thead>' +
        '<tbody>' + rows.map(function (label, index) {
          return '<tr><td>' + (index + 1) + '</td><td class="b012-text-start">' + label + '</td>' +
            FOOD_JUSTIFICATION_KEYS.map(function (key) {
              const inputClass = tableId.startsWith('reduction') ? 'reduction-input' : 'increase-input';
              return '<td><input type="number" class="form-control form-control-sm text-center ' + inputClass + '" value="0.00" step="0.01" data-col="' + key + '"></td>';
            }).join('') + '</tr>';
        }).join('') + '</tbody>' +
        '<tfoot class="fw-bold bg-light"><tr><td colspan="2">' + footerLabel + '</td>' +
        FOOD_JUSTIFICATION_KEYS.map(function (key) {
          const prefix = tableId.startsWith('reduction') ? 'reduction' : 'increase';
          return '<td id="' + prefix + '_total_' + key + '">0.00</td>';
        }).join('') + '</tr></tfoot>';
    }

    function getITReductionRows(stdType) {
      return isITISMSStandardType(stdType) ? IT_ISMS_REDUCTION_ROWS : IT_BCMS_INCREASE_ROWS;
    }

    function getITIncreaseRows(stdType) {
      return isITISMSStandardType(stdType) ? IT_ISMS_INCREASE_ROWS : IT_BCMS_INCREASE_ROWS;
    }

    function renderMDQMSJustificationTable(tableId, rows, footerLabel) {
      const table = document.getElementById(tableId);
      if (!table) return;
      const inputClass = tableId.startsWith('reduction') ? 'reduction-input' : 'increase-input';
      const totalPrefix = tableId.startsWith('reduction') ? 'reduction' : 'increase';

      table.innerHTML =
        '<colgroup><col class="b012-w42px"><col><col class="b012-w16"></colgroup>' +
        '<thead><tr><th>S No.</th><th>Justifications</th><th>' + JUSTIFICATION_KEY_LABELS.mdqms + '</th></tr></thead>' +
        '<tbody>' + rows.map(function (label, index) {
          return '<tr><td>' + (index + 1) + '</td><td class="b012-text-start">' + label + '</td>' +
            '<td><input type="number" class="form-control form-control-sm text-center ' + inputClass + '" value="0.00" step="0.01" data-col="' + MDQMS_JUSTIFICATION_KEYS[0] + '"></td></tr>';
        }).join('') + '</tbody>' +
        '<tfoot class="fw-bold bg-light"><tr><td colspan="2">' + footerLabel + '</td><td id="' + totalPrefix + '_total_' + MDQMS_JUSTIFICATION_KEYS[0] + '">0.00</td></tr></tfoot>';
    }

    function renderITBCMSIncreaseTable(stdType) {
      const table = document.getElementById('increase_justifications_table');
      if (!table) return;
      if (isITISMSStandardType(stdType)) {
        renderITISMSComplexityMatrix(table, stdType);
        return;
      }
      const rows = getITIncreaseRows(stdType);

      table.innerHTML =
        '<colgroup><col class="b012-w42px"><col><col class="b012-w18"></colgroup>' +
        '<thead><tr><th>S No.</th><th>Justifications</th><th>Contract</th></tr></thead>' +
        '<tbody>' + rows.map(function (label, index) {
          return '<tr><td>' + (index + 1) + '</td><td class="b012-text-start">' + label + '</td>' +
            '<td><input type="number" class="form-control form-control-sm text-center increase-input" value="0.00" step="0.01" data-col="' + (isITISMSStandardType(stdType) ? 'isms' : 'bcms') + '"></td></tr>';
        }).join('') + '</tbody>' +
        '<tfoot class="fw-bold bg-light"><tr><td colspan="2">Sum of Increased MD&apos;s &nbsp;&nbsp; <span class="fw-bold">Total</span></td><td id="increase_total_' + (isITISMSStandardType(stdType) ? 'isms' : 'bcms') + '">0.00</td></tr></tfoot>';
    }

    function renderITISMSComplexityMatrix(table, stdType) {
      if (isITSchemesStandardType(stdType)) {
        table.innerHTML =
          '<tbody>' +
          '<tr><td style="width:42px;" class="text-center align-top fw-bold">16.</td><td colspan="4" class="text-start fw-bold">With reference to the grading in B072-AI, following increment / reduction is applicable in the Mandays (For AIMS)</td></tr>' +
          '<tr><td rowspan="5" colspan="2" class="text-center align-middle fw-bold fs-5">Business</td><td colspan="3" class="text-center fw-bold fs-5">AI System</td></tr>' +
          '<tr><td class="text-center fw-bold">Low<br>(from 3 to 4)</td><td class="text-center fw-bold">Medium<br>(from 5 to 7)</td><td class="text-center fw-bold">High<br>(from 8 to 9)</td></tr>' +
          '<tr><td class="text-center fw-bold">High<br>(from 5 to 6)<br><span class="fw-normal">+5 %<br>to<br>+20 %</span></td><td class="text-center">+10 %<br>to<br>+50 %</td><td class="text-center">+20 %<br>to<br>+100 %</td></tr>' +
          '<tr><td class="text-center fw-bold">Medium<br>(from 3 to 4)<br><span class="fw-normal">-5 %<br>to<br>-10 %</span></td><td class="text-center">0 %</td><td class="text-center">+10 %<br>to<br>+50 %</td></tr>' +
          '<tr><td class="text-center fw-bold">Low<br>(2)<br><span class="fw-normal">-10 %<br>to<br>-30 %</span></td><td class="text-center">-5 %<br>to<br>-10 %</td><td class="text-center">+5 %<br>to<br>+20 %</td></tr>' +
          '<tr><td colspan="4" class="text-start fw-bold">Final Reduction/Increment in Mandays:</td><td><input type="text" class="form-control form-control-sm text-center" id="increase_total_isms" name="it_isms_final_reduction_increment"></td></tr>' +
          '</tbody>';
        return;
      }
      table.innerHTML =
        '<tbody>' +
        '<tr><td rowspan="7" style="width:42px;" class="text-center align-middle fw-bold">14.</td><td colspan="5" class="text-start">With reference to the grading in B072, Following increment / reduction is applicable in the mandays</td></tr>' +
        '<tr><td rowspan="5" class="align-middle fw-bold" style="width:11%;">Business<br>Complexity</td><td style="width:20%;"></td><td colspan="3">IT complexity</td></tr>' +
        '<tr><td></td><td>Low (From 3 to 4)</td><td>Medium (From 5 to 6)</td><td>High (From 7 to 9)</td></tr>' +
        '<tr><td>High (From 7 to 9)</td><td>+5% To +20%</td><td>+10% To +50%</td><td>+20% To +100%</td></tr>' +
        '<tr><td>Medium (From 5 to 6)</td><td>-5% To -10%</td><td>0%</td><td>+10% To +50%</td></tr>' +
        '<tr><td>Low (From 3 to 4)</td><td>-10% To -30%</td><td>-5% To -10%</td><td>+5% To +20%</td></tr>' +
        '<tr><td colspan="4" class="text-start fw-bold">Final Reduction/Increment in Mandays:</td><td><input type="text" class="form-control form-control-sm text-center" id="increase_total_isms" name="it_isms_final_reduction_increment" value="0%"></td></tr>' +
        '</tbody>';
    }

    function renderITBCMSReductionTable(stdType) {
      const table = document.getElementById('reduction_justifications_table');
      if (!table) return;
      const rows = getITReductionRows(stdType);
      table.innerHTML =
        '<caption class="caption-bottom text-start small">(Please add more columns as per the requirement and complete the table)</caption>' +
        '<colgroup><col class="b012-w42px"><col><col class="b012-w14"><col class="b012-w14"><col class="b012-w14"><col class="b012-w14"></colgroup>' +
        '<thead><tr><th>SN</th><th>Justifications</th><th>Central Function<br>(Man-days)</th><th>Location-1<br>(Man-days)</th><th>Location-2<br>(Man-days)</th><th>Location-3<br>(Man-days)</th></tr></thead>' +
        '<tbody>' + rows.map(function (label, index) {
          return '<tr><td>' + (index + 1) + '.</td><td class="b012-text-start">' + label + '</td>' +
            ['central', 'location1', 'location2', 'location3'].map(function (key) {
              return '<td><input type="number" class="form-control form-control-sm text-center reduction-input" value="0.00" step="0.01" data-col="' + key + '"></td>';
            }).join('') + '</tr>';
        }).join('') + '</tbody>' +
        '<tfoot class="fw-bold bg-light"><tr><td colspan="2">' + (isITISMSStandardType(stdType) ? 'Sum of total Reduction' : 'Sum of Increased MD&apos;s') + '</td><td id="reduction_total_central">0.00</td><td id="reduction_total_location1">0.00</td><td id="reduction_total_location2">0.00</td><td id="reduction_total_location3">0.00</td></tr></tfoot>';
    }

    function configureJustificationTables(stdType) {
      captureJustificationDefaults();
      if (isFoodSchemeType(stdType)) {
        renderFoodJustificationTable(
          'reduction_justifications_table',
          FOOD_REDUCTION_ROWS,
          'Sum of Reduction (Shall not Exceed 30%)'
        );
        renderFoodJustificationTable(
          'increase_justifications_table',
          FOOD_INCREASE_ROWS,
          "Sum of Increased MD's"
        );
      } else if (isMDQMSStandardType(stdType)) {
        renderMDQMSJustificationTable(
          'reduction_justifications_table',
          MDQMS_REDUCTION_ROWS,
          'Sum of Reduction (Shall not Exceed 20% for S. No. 1 to 3 and 50% for S. No. 4)'
        );
        renderMDQMSJustificationTable(
          'increase_justifications_table',
          MDQMS_INCREASE_ROWS,
          "Sum of Increased MD's"
        );
      } else if (isITStandardType(stdType)) {
        renderITBCMSReductionTable(stdType);
        renderITBCMSIncreaseTable(stdType);
      } else {
        const reductionTable = document.getElementById('reduction_justifications_table');
        const increaseTable = document.getElementById('increase_justifications_table');
        if (reductionTable && justificationDefaultMarkup.reduction) reductionTable.innerHTML = justificationDefaultMarkup.reduction;
        if (increaseTable && justificationDefaultMarkup.increase) increaseTable.innerHTML = justificationDefaultMarkup.increase;
      }
      attachJustificationListeners();
      calculateTableTotals('reduction_justifications_table');
      calculateTableTotals('increase_justifications_table');
    }

    function setReviewRowLabel(fieldName, label) {
      const field = document.querySelector('[name="' + fieldName + '"]');
      const row = field?.closest('tr');
      if (row && row.cells.length > 1) row.cells[1].textContent = label;
    }

    function setDisplayState(el, visible, visibleDisplay) {
      if (!el) return;
      el.classList.toggle('b012-hidden-initial', !visible);
      el.style.display = visible ? (visibleDisplay || '') : 'none';
    }

    function setReviewRowVisible(fieldName, visible) {
      const row = document.querySelector('[name="' + fieldName + '"]')?.closest('tr');
      setDisplayState(row, visible);
    }

    function getReviewRow(fieldName) {
      return document.querySelector('[name="' + fieldName + '"]')?.closest('tr') || null;
    }

    function setSectionTitle(selector, text) {
      const el = document.querySelector(selector);
      if (el) el.textContent = text;
    }

    function setElementVisible(selector, visible, visibleDisplay) {
      const el = document.querySelector(selector);
      setDisplayState(el, visible, visibleDisplay);
    }

    function setTableSectionVisible(titleSelector, tableSelector, visible) {
      setElementVisible(titleSelector, visible);
      const table = document.querySelector(tableSelector);
      setDisplayState(table?.closest('.table-responsive') || table, visible);
    }

    function setContractTableHeaderMode(itMode) {
      const headers = document.querySelectorAll('#iso_review_table thead th');
      if (headers.length >= 3) {
        const itSchemesMode = isITSchemesStandardType();
        headers[0].textContent = itMode ? 'S No.' : 'SNo.';
        headers[1].textContent = itSchemesMode ? 'DESCRIPTION' : (itMode ? 'Stage DESCRIPTION' : 'Description');
        headers[2].textContent = itSchemesMode ? 'Contract/Post Contract' : (itMode ? 'Contract' : 'Details');
      }
    }

    function applyITSchemesContractReviewLayout(enabled) {
      if (!enabled) return;

      setReviewRowLabel('company_profile_quest_filled', 'Company Profile & relevant Additional Questionnaire Filled');
      setReviewRowLabel('geo_location_within_accreditation', 'Is the Geographic Location within the scope of accreditation');
      setReviewRowLabel('any_change_in_proposal', 'Any change to the proposal sent');
      setReviewRowLabel('application_form_b002_filled', 'Application form B002 Filled or not');
      setReviewRowLabel('iaf_code_technical_area', 'IAF Code');
      setReviewRowLabel('outsourced_process', 'Outsource Processes');
      setReviewRowLabel('no_of_employees', 'No of Employees/Shifts');
      setReviewRowLabel('accreditation_available', 'Required Accreditation Available');
      setReviewRowLabel('accepted_declined_status', 'Accepted / Declined (If declined, pl. provide reason)');
      setReviewRowLabel('prior_audit_results', 'Result(s) of any prior audits (if conducted)');
      setReviewRowLabel('significant_changes_bcms', getITStandardConfig('it_schemes').documentedInfoLabel);

      setReviewRowVisible('process_complexity', false);
      setReviewRowVisible('nace_02_code', false);
      setReviewRowVisible('statutory_requirements', false);
      setReviewRowVisible('non_applicable_requirements', false);
      setReviewRowVisible('shift_exclusion_justification', false);

      const proposalField = document.querySelector('[name="if_change_review_remarks"]');
      if (proposalField) proposalField.placeholder = 'If yes, please write review remarks';
      const b002Field = document.querySelector('[name="if_no_send_form_get_filled"]');
      if (b002Field) b002Field.placeholder = 'If no, send the form & get it filled';
      const communicationMode = document.querySelector('[name="communication_mode"]');
      if (communicationMode) communicationMode.placeholder = 'If yes, then state mode of communication';

      const cpnLabel = document.getElementById('client_permanent_no_label');
      if (cpnLabel) cpnLabel.textContent = 'Client Permanent Number (CPN)';
      document.querySelectorAll('.b012-it-schemes-date-field').forEach(function (field) {
        setDisplayState(field, true, 'block');
      });

      const teamTitle = document.querySelector('.team-selection-title');
      if (teamTitle) {
        teamTitle.textContent = 'Auditors (Internal / External) (Stage-01) / Auditors (Internal / External) (Stage-02)/ SA/ REA/ SRA / Technical Expert with Code (Internal/External)';
      }
    }

    function setITBCMSModeVisibility(itMode) {
      const ismsMode = isITISMSStandardType();
      document.querySelectorAll('.b012-it-bcms-row').forEach(function (row) {
        setDisplayState(row, itMode);
      });
      document.querySelectorAll('.b012-it-offsite-inline-row').forEach(function (row) {
        setDisplayState(row, false);
      });
      document.querySelectorAll('.b012-it-bcms-field').forEach(function (field) {
        setDisplayState(field, itMode);
      });
      document.querySelectorAll('.b012-it-bcms-review-row').forEach(function (row) {
        setDisplayState(row, itMode);
      });
      document.querySelectorAll('.b012-it-bcms-after-review').forEach(function (block) {
        setDisplayState(block, itMode);
      });
      document.querySelectorAll('.b012-it-appendix-a').forEach(function (block) {
        setDisplayState(block, itMode);
      });
      document.querySelectorAll('.b012-it-bcms-continuation').forEach(function (block) {
        setDisplayState(block, itMode && !ismsMode);
      });
      document.querySelectorAll('.b012-it-bcms-multisite-programme').forEach(function (block) {
        setDisplayState(block, itMode && !ismsMode);
      });
      document.querySelectorAll('.b012-it-isms-appendix-extra').forEach(function (block) {
        setDisplayState(block, itMode && ismsMode);
      });
      document.querySelectorAll('.b012-it-pims-multisite-programme').forEach(function (block) {
        block.style.display = (itMode && isITPIMSStandardType()) ? '' : 'none';
      });
      document.querySelectorAll('.b012-it-isms-multisite-programme').forEach(function (block) {
        block.style.display = (itMode && ismsMode && !isITPIMSStandardType()) ? '' : 'none';
      });
      document.querySelectorAll('.b012-it-isms-md-justification-tables').forEach(function (block) {
        block.style.display = (itMode && ismsMode && !isITPIMSStandardType()) ? '' : 'none';
      });
      document.querySelectorAll('.appendix-a').forEach(function (block) {
        if (itMode) setDisplayState(block, false);
      });

      const clientNoLabel = document.getElementById('client_permanent_no_label');
      if (clientNoLabel) clientNoLabel.textContent = itMode ? 'CPN No.' : 'Client Permanent No.';

      setElementVisible('#effective_personnel_title', true);
      setElementVisible('#effective_personnel_table', true);
      setElementVisible('#reduction_justifications_title', !ismsMode);
      setElementVisible('#reduction_justifications_table', !ismsMode);
      setElementVisible('#client_docs_title', !itMode);
      setElementVisible('#client_docs_table', !itMode);
      setElementVisible('#manday_summary_title', !itMode);
      setElementVisible('#manday_summary_table', !itMode);
      setElementVisible('#qeo_justification_notes_block', !itMode);
      setElementVisible('#it_offsite_audit_title', itMode && !ismsMode);
      setElementVisible('#it_offsite_audit_block', itMode && !ismsMode);
      setElementVisible('#mdqms_offsite_audit_title', false);
      setElementVisible('#mdqms_offsite_audit_block', false);
      setElementVisible('#mdqms_justification_notes_block', false);
      if (!itMode) applyITBCMSAppendixLabels(false);
    }

    function setFieldBlockLabel(selector, text) {
      const field = document.querySelector(selector);
      const label = field?.closest('.mb-3')?.querySelector('label');
      if (label) label.textContent = text;
    }

    function configureISMSContractReviewRows(stdType) {
      const ismsMode = isITISMSStandardType(stdType) && !isITSchemesStandardType(stdType);
      const processField = document.querySelector('[name="process_complexity"]');
      const processRow = getReviewRow('process_complexity');
      const iafCell = document.querySelector('[name="iaf_code_technical_area"]')?.closest('td');

      if (!itIsmsProcessComplexityHome && processField && processField.parentNode) {
        itIsmsProcessComplexityHome = {
          parent: processField.parentNode,
          nextSibling: processField.nextSibling
        };
      }

      if (processRow) processRow.style.display = ismsMode ? 'none' : '';

      if (processField && iafCell && ismsMode) {
        let wrap = document.getElementById('it_isms_complexity_inline');
        if (!wrap) {
          wrap = document.createElement('div');
          wrap.id = 'it_isms_complexity_inline';
          wrap.className = 'mt-2';
        }
        iafCell.appendChild(wrap);
        wrap.appendChild(processField);
        processField.classList.add('mt-1');
        processField.placeholder = 'Complexity, e.g. Medium';
      } else if (processField && itIsmsProcessComplexityHome?.parent) {
        itIsmsProcessComplexityHome.parent.insertBefore(processField, itIsmsProcessComplexityHome.nextSibling);
        processField.classList.remove('mt-1');
        processField.placeholder = '';
        document.getElementById('it_isms_complexity_inline')?.remove();
      }
    }

    function applyITSchemeText(stdType) {
      if (!isITStandardType(stdType)) return;
      const config = getITStandardConfig(stdType);
      setReviewRowLabel('significant_changes_bcms', config.documentedInfoLabel);
      setFieldBlockLabel('.b012-it-bcms-after-review [name="statutory_requirements"]', 'Statutory /Regulatory /Other Requirements:');
      setFieldBlockLabel('.b012-it-bcms-after-review [name="shift_exclusion_justification"]', 'Please justify if any other/night shift are to be included in the audit plan or if to be excluded:');

      if (isITISMSStandardType(stdType)) {
        setValue('statutory_requirements', 'IT Act, GST, DPDP, NDA, Federal Trade Commission Act, SEC Cybersecurity Disclosure Rules.');
        setValue('non_applicable_requirements', 'NA');
        setValue('shift_exclusion_justification', 'General Shift');
        setValue('justification_and_calculation_notes', 'Total Employee  -  15\nTotal Mandays = 06\nSA = 02MD\nREA = 04MD');
      }

      const appendixTitle = document.querySelector('.b012-it-appendix-a h5:nth-of-type(2)');
      if (appendixTitle) appendixTitle.textContent = config.appendixTitleSuffix;
      const tempProgramme = document.querySelector('.b012-it-appendix-a .fw-bold.mb-2');
      if (tempProgramme) tempProgramme.textContent = isITISMSStandardType(stdType)
        ? 'Three Years Programme on Sampling Basis for Temporary Sites-NA'
        : 'Three Years Programme on Sampling Basis for Temporary Sites:';
    }

    function applyITBCMSAppendixLabels(itMode, stdType) {
      const appendix = document.querySelector('.appendix-a');
      if (!appendix) return;
      const config = getITStandardConfig(stdType);
      const header = appendix.querySelector('.card-header');
      if (header && itMode) header.innerHTML = 'APPENDIX A - B012<br>' + config.appendixTitleSuffix.replace(/&/g, '&amp;');
      if (header && !itMode) header.textContent = 'Appendix A: Temporary & Multi-Site Organisation';

      const tempTitle = appendix.querySelector('.food-temp-programme-title');
      if (tempTitle && itMode) tempTitle.textContent = 'Three Years Programme on Sampling Basis for Temporary Sites' + (isITISMSStandardType(stdType) ? '-NA' : ':');

      const multisiteTitle = appendix.querySelector('.appendix-multisite-title');
      if (multisiteTitle && itMode) multisiteTitle.textContent = 'Three Years Programme on Sampling Basis for Multi Site Organisations';

      const auditTitle = appendix.querySelector('.appendix-audit-title');
      if (auditTitle && itMode) auditTitle.textContent = 'Audit Programme for locations/sites in Temporary/Multi Site Organization:';

      const tempMain = appendix.querySelector('[data-appendix-summary="temporary"] th[data-qeo-html]');
      if (tempMain && itMode) tempMain.innerHTML = 'Total No. of Temporary<br>Sites :';

      const multisiteMain = appendix.querySelector('[data-appendix-summary="multisite"] th[data-qeo-html]');
      if (multisiteMain && itMode) multisiteMain.innerHTML = 'Total Locations :<br><br>Total Locations (sampled)<br>CF + 0 Locations';

      const mainTable = document.getElementById('multi_site_main_table');
      if (mainTable && itMode) {
        const labels = Array.from(mainTable.querySelectorAll('th'));
        labels.forEach(function (th) {
          if (th.textContent.trim() === 'Nace/Scope') th.textContent = "Client's Business Sector";
        });
      }
    }

    function getSectionPair(titleId, tableOrBlockId) {
      return {
        title: document.getElementById(titleId),
        block: document.getElementById(tableOrBlockId)?.closest('.table-responsive') || document.getElementById(tableOrBlockId)
      };
    }

    function moveSectionPairBefore(pair, referenceNode) {
      if (!pair.title || !pair.block || !referenceNode || !referenceNode.parentNode) return;
      referenceNode.parentNode.insertBefore(pair.title, referenceNode);
      referenceNode.parentNode.insertBefore(pair.block, referenceNode);
    }

    function moveSectionPairAfter(pair, previousNode) {
      if (!pair.title || !pair.block || !previousNode || !previousNode.parentNode) return;
      const parent = previousNode.parentNode;
      const next = previousNode.nextSibling;
      parent.insertBefore(pair.title, next);
      parent.insertBefore(pair.block, pair.title.nextSibling);
    }

    function ensureITISMSJustificationBlock() {
      let block = document.getElementById('it_isms_justification_block');
      if (!block) {
        block = document.createElement('div');
        block.id = 'it_isms_justification_block';
        block.className = 'table-responsive';
        block.innerHTML =
          '<table class="table table-bordered mb-0">' +
          '<tbody><tr><td style="width:42px;" class="text-center fw-bold">15.</td>' +
          '<td class="text-start fw-bold">Justifications: (Factor Affect IT and Business Complexity Grading): IT complexity and Business complexity lies in from 5 to 6. So, there is no need to increase or decrease mandays.</td></tr></tbody>' +
          '</table>';
      }
      return block;
    }

    function ensureITISMSPiiBlock() {
      let block = document.getElementById('it_isms_pii_block');
      if (!block) {
        block = document.createElement('div');
        block.id = 'it_isms_pii_block';
        block.className = 'table-responsive';
      }
      block.innerHTML = isITSchemesStandardType()
        ? '<table class="table table-bordered mb-0"><tbody>' +
          '<tr><td rowspan="3" style="width:42px;" class="text-center align-middle fw-bold">18.</td><td class="text-start">PII Processor/ Controller/ Both<br><strong>(PIMS Specific)</strong></td><td><input type="text" class="form-control text-center pii-role-input" name="it_isms_pii_processor_controller" value="NA"></td></tr>' +
          '<tr><td class="text-start">AI Producer/ AI Provider/ AI User/ Multiple role<br><strong>(AIMS Specific)</strong></td><td><input type="text" class="form-control text-center" name="it_schemes_ai_role" value="NA"></td></tr>' +
          '<tr><td class="text-start">Type of Audit (Single/ Joint/ Integrated/ combined)</td><td><input type="text" class="form-control text-center" name="it_schemes_audit_type"></td></tr>' +
          '</tbody></table>'
        : '<table class="table table-bordered mb-0">' +
          '<tbody><tr><td style="width:42px;" class="text-center fw-bold">17.</td>' +
          '<td class="text-start">PII Processor/ Controller/ Both<br>(PIMS Specific)</td>' +
          '<td><input type="text" class="form-control text-center pii-role-input" name="it_isms_pii_processor_controller" value="NA"></td></tr></tbody>' +
          '</table>';
          
      setTimeout(function() {
          const roleInput = block.querySelector('.pii-role-input');
          if (roleInput) {
              roleInput.addEventListener('input', validatePIMSMandays);
          }
      }, 0);
      
      return block;
    }

    function ensureITISMSPimsAuditTimeBlock() {
      let block = document.getElementById('it_isms_pims_audit_time_block');
      if (!block) {
        block = document.createElement('div');
        block.id = 'it_isms_pims_audit_time_block';
        block.className = 'table-responsive mt-3';
      }
      block.innerHTML =
        '<table class="table table-bordered mb-0">' +
        '<thead><tr class="bg-light"><th style="width:42px;"></th><th class="text-center">Description (PIMS Specific)</th><th style="width:120px;">PRA</th><th style="width:120px;">RA</th><th style="width:120px;">SA</th><th style="width:120px;">REA</th></tr></thead>' +
        '<tbody><tr>' +
        '<td class="text-center align-middle fw-bold">' + (isITSchemesStandardType() ? '19.' : '18.') + '</td>' +
        '<td class="text-start">' +
        'As per PS 9.1.4 of ISO 27006-2<br>' +
        '20 % of the audit time (if the audit client is a PII processor)<br>' +
        '30 % of the audit time (if the audit client is a PII controller)<br>' +
        '50 % of the audit time (if the audit client is both PII controller and processor)' +
        '</td>' +
        '<td class="align-middle"><input type="number" step="0.01" class="form-control form-control-sm text-center it-manday-input pims-manday-input" name="it_pims_pra_mandays" placeholder="PRA" value=""></td>' +
        '<td class="align-middle"><input type="number" step="0.01" class="form-control form-control-sm text-center it-manday-input pims-manday-input" name="it_pims_ra_mandays" placeholder="RA" value=""></td>' +
        '<td class="align-middle"><input type="number" step="0.01" class="form-control form-control-sm text-center it-manday-input pims-manday-input" name="it_pims_sa_mandays" placeholder="SA" value=""></td>' +
        '<td class="align-middle"><input type="number" step="0.01" class="form-control form-control-sm text-center it-manday-input pims-manday-input" name="it_pims_rea_mandays" placeholder="REA" value=""></td>' +
        '</tr>' +
        '<tr><td colspan="6" class="text-start small text-muted fst-italic">' +
        'Note* The additional audit time for an initial PIMS audit (stage 1 and stage 2) shall be at least 2,5 days for PII processors, 3 days for PII controllers or 3,5 days for both, if the values calculated from additional mandays of PIMS is lower.' +
        '</td></tr>' +
        '</tbody></table>';
      return block;
    }

    function ensureITISMSCertifiedAdditionalBlock() {
      let block = document.getElementById('it_isms_certified_additional_block');
      if (!block) {
        block = document.createElement('div');
        block.id = 'it_isms_certified_additional_block';
        block.className = 'table-responsive';
      }
      block.innerHTML =
        '<table class="table table-bordered mb-0">' +
        '<tbody><tr><td style="width:42px;" class="text-center fw-bold">' + (isITSchemesStandardType() ? '20.' : '19.') + '</td>' +
        '<td class="text-start">0.5 man-day additional in case if client is already<br>ISMS certified to verify ISMS effectiveness<br>(PIMS specific)</td>' +
        '<td class="text-center"><label class="me-4">Applicable<input type="checkbox" name="it_isms_certified_applicable" class="ms-1"></label><label>Not Applicable<input type="checkbox" name="it_isms_certified_not_applicable" class="ms-1" checked></label></td></tr>' +
        '</tbody></table>';
      return block;
    }

    function ensureITISMSReviewBlock() {
      let block = document.getElementById('it_isms_review_block');
      if (!block) {
        block = document.createElement('div');
        block.id = 'it_isms_review_block';
        block.className = 'table-responsive';
      }
      block.innerHTML =
        '<table class="table table-bordered mb-0">' +
        '<tbody><tr><td style="width:42px;" class="text-center align-middle fw-bold">' + (isITSchemesStandardType() ? '21.' : '20.') + '</td>' +
        '<td class="text-start" style="width:210px;">Reviewed at H.O. by<br><br>IAF Code of Reviewer (In case of High complexity)</td>' +
        '<td><div class="row g-2">' +
        '<div class="col-md-6"><label class="form-label mb-1">Name:</label><input type="text" name="it_isms_review_at_ho_name" class="form-control form-control-sm"></div>' +
        '<div class="col-md-6"><label class="form-label mb-1">Date:</label><input type="date" name="it_isms_review_at_ho_date" class="form-control form-control-sm"></div>' +
        '<div class="col-12"><input type="text" name="it_isms_reviewer_code_complexity" class="form-control form-control-sm"></div>' +
        '</div></td></tr></tbody>' +
        '</table>';
      return block;
    }

    function ensureITISMSIndependentVerificationBlock() {
      let block = document.getElementById('it_isms_independent_verification_block');
      if (!block) {
        block = document.createElement('div');
        block.id = 'it_isms_independent_verification_block';
        block.className = 'table-responsive';
      }
      block.innerHTML =
        '<table class="table table-bordered mb-0">' +
        '<tbody><tr><td style="width:42px;" class="text-center fw-bold">' + (isITSchemesStandardType() ? '22.' : '21.') + '</td>' +
        '<td class="text-start" style="width:260px;">Independent Verification by Quality</td>' +
        '<td><input type="text" name="it_isms_independent_verification_by_quality" class="form-control"></td></tr></tbody>' +
        '</table>';
      return block;
    }

    function ensureITSMSDecreaseFactorsBlock() {
      let block = document.getElementById('it_sms_decrease_factors_block');
      if (!block) {
        block = document.createElement('div');
        block.id = 'it_sms_decrease_factors_block';
        block.className = 'table-responsive mt-3';
      }

      const rows = [
        'A low rate of change to the SMS and the services.',
        'Previously demonstrated effective performance of the SMS, e.g. previously certified with another accredited certification body.',
        'Combined audit of the SMS with one or more other relevant management systems.',
        'Prior knowledge of the organization, e.g. already certified to another standard by the same certification body',
        'A single, simple service.',
        'Identical activities performed on all shifts, with appropriate evidence of equivalent performance on all shifts, e.g. service desk.',
        'A significant proportion of service management personnel carry out a similar simple function.',
        'Single site with low number of personnel.',
        'A low level of reliance on other parties, such as suppliers, internal groups or customers acting as suppliers, involved in the provision of services.'
      ];

      block.innerHTML =
        '<table class="table table-bordered mb-0 align-middle">' +
        '<thead>' +
        '<tr><th colspan="4" class="text-center fw-bold" style="background:#8db3df;">Factors which can decrease audit time (IT-SMS)</th></tr>' +
        '<tr><th style="width:42px;"></th><th class="text-center fw-bold fs-5">Potential decrease factors</th><th class="text-center fw-bold" style="width:115px;">Percentage</th><th class="text-center fw-bold" style="width:95px;">Mandays</th></tr>' +
        '</thead>' +
        '<tbody>' +
        rows.map(function (label, index) {
          const rowNo = index + 1;
          return '<tr>' +
            '<td class="text-center align-top">' + rowNo + '.</td>' +
            '<td class="text-start">' + label + '</td>' +
            '<td><input type="number" step="0.01" class="form-control form-control-sm text-center" name="it_sms_decrease_percentage_' + rowNo + '" value="0"></td>' +
            '<td><input type="number" step="0.01" class="form-control form-control-sm text-center" name="it_sms_decrease_mandays_' + rowNo + '" value="0"></td>' +
            '</tr>';
        }).join('') +
        '<tr>' +
        '<td></td>' +
        '<td class="text-start fw-bold">Sum of Decreased Mandays</td>' +
        '<td><input type="number" step="0.01" class="form-control form-control-sm text-center" name="it_sms_decrease_percentage_total" value="0"></td>' +
        '<td><input type="number" step="0.01" class="form-control form-control-sm text-center" name="it_sms_decrease_mandays_total" value="0"></td>' +
        '</tr>' +
        '<tr><td colspan="4" class="text-start small">(Note: Sum of Reduction shall not Exceed 30%)</td></tr>' +
        '</tbody>' +
        '</table>';
      return block;
    }

    function buildITSchemesFactorTable(title, factorHeader, namePrefix, rows, totalLabel, noteText, defaultZero) {
      return '<table class="table table-bordered mb-0 align-middle">' +
        '<thead>' +
        '<tr><th colspan="4" class="text-center fw-bold" style="background:#8db3df;">' + title + '</th></tr>' +
        '<tr><th style="width:42px;"></th><th class="text-center fw-bold fs-5">' + factorHeader + '</th><th class="text-center fw-bold" style="width:115px;">Percentage</th><th class="text-center fw-bold" style="width:95px;">Mandays</th></tr>' +
        '</thead>' +
        '<tbody>' +
        rows.map(function (label, index) {
          const rowNo = index + 1;
          const value = defaultZero ? ' value="0"' : '';
          return '<tr>' +
            '<td class="text-center align-top">' + rowNo + '.</td>' +
            '<td class="text-start">' + label + '</td>' +
            '<td><input type="number" step="0.01" class="form-control form-control-sm text-center" name="' + namePrefix + '_percentage_' + rowNo + '"' + value + '></td>' +
            '<td><input type="number" step="0.01" class="form-control form-control-sm text-center" name="' + namePrefix + '_mandays_' + rowNo + '"' + value + '></td>' +
            '</tr>';
        }).join('') +
        '<tr>' +
        '<td></td>' +
        '<td class="text-start fw-bold">' + totalLabel + '</td>' +
        '<td><input type="number" step="0.01" class="form-control form-control-sm text-center" name="' + namePrefix + '_percentage_total"' + (defaultZero ? ' value="0"' : '') + '></td>' +
        '<td><input type="number" step="0.01" class="form-control form-control-sm text-center" name="' + namePrefix + '_mandays_total"' + (defaultZero ? ' value="0"' : '') + '></td>' +
        '</tr>' +
        (noteText ? '<tr><td colspan="4" class="text-start small">' + noteText + '</td></tr>' : '') +
        '</tbody>' +
        '</table>';
    }

    function ensureITSchemesQmsBcmsFactorsBlock() {
      let block = document.getElementById('it_schemes_qms_bcms_factors_block');
      if (!block) {
        block = document.createElement('div');
        block.id = 'it_schemes_qms_bcms_factors_block';
        block.className = 'table-responsive mt-3';
      }

      const qmsDecreaseRows = [
        'Client is not "design responsible" or other standard elements are not covered in the scope',
        'Very small site for number of personnel (e.g. office complex only)',
        'Maturity of management system',
        'Prior knowledge of the client management system (e.g. already certified to another standard by the same CAB)',
        'Client Preparedness for certification',
        'High Level of Automation',
        'Where staff include a number of people who work “off location” e.g. salespersons, drivers, service personnel, etc. and it is possible to substantially audit compliance of their activities with the system through review of records'
      ];
      const qmsIncreaseRows = [
        'Complicated logistics involving more than one building or location where work is carried out, e.g. a separate Design Centre must be audited.',
        'Staff Speaking in more than one language (requiring interpreter)',
        'Very Large Site for No of Personnel',
        'High degree of regulation (e.g. food, drugs, aerospace, nuclear power, etc.).',
        'System covers highly complex processes or relatively high number of unique activities.',
        'Temporary Site Visit (Depends on No. of Sites)',
        'Activities considered to be of high risk',
        'Outsourced functions or processes'
      ];
      const bcmsDecreaseRows = qmsDecreaseRows.slice();
      const bcmsIncreaseRows = qmsIncreaseRows.slice();
      const ismsDecreaseRows = [
        'Complexity of the ISMS',
        'The type(s) of business performed within the scope of the ISMS',
        'Previously demonstrated performance of the ISMS',
        'Extent and diversity of technology utilized in the implementation of the various components of the ISMS (e.g. number of different IT platforms, number of segregated networks)',
        'Extent of outsourcing and third-party arrangements used within the scope of the ISMS',
        'Extent of information system development',
        'Number of sites and number of disaster recovery (DR) sites',
        'The number and complexity of controls',
        'For surveillance or re-certification audit: the amount and extent of change relevant to the ISMS in accordance with ISO/IEC 17021-1:2015, 8.5.3'
      ];
      const ismsIncreaseRows = [
        'Complexity of the ISMS (e.g. criticality of information, risk situation of the ISMS, etc.)',
        'The type(s) of business performed within scope of the ISMS',
        'Extent and diversity of technology utilized in the implementation of the various components of the ISMS (e.g. number of different IT platforms, number of segregated networks)',
        'Extent of outsourcing and third-party arrangements used within the scope of the ISMS',
        'Extent of information system development',
        'Number of sites and number of Disaster Recovery (DR) sites',
        'For surveillance or re-certification audit: The amount and extent of change relevant to the ISMS in accordance with ISO/IEC 17021-1, 8.5.3.',
        'Complicated logistics involving more than one building or location in the scope of the ISMS',
        'Staff speaking more than one language (requiring interpreter(s) or preventing individual auditors from working independently) or documentation provided in more than one language',
        'Activities that require visiting temporary sites to confirm the activities of the permanent sites(s) whose management system is subject to certification (see paragraph below next list)',
        'High number of standards and regulations that apply to the ISMS.'
      ];
      const pimsDecreaseRows = [
        'Complexity of the ISMS (e.g. criticality of information, risk situation of the ISMS, etc.)',
        'The type(s) of business performed within scope of the ISMS',
        'Extent and diversity of technology utilized in the implementation of the various components of the ISMS (e.g. number of different IT platforms, number of segregated networks)',
        'Extent of outsourcing and third-party arrangements used within the scope of the ISMS',
        'Extent of information system development',
        'Number of sites and number of Disaster Recovery (DR) sites',
        '<strong>For surveillance or re-certification audit:</strong> The amount and extent of change relevant to the ISMS in accordance with ISO/IEC 17021-1, 8.5.3.',
        'previously demonstrated performance of the ISMS',
        'no/low risk product/processes',
        'processes involving a single general activity (e.g. service only)',
        'high percentage of persons doing work under the organization’s control performing the same tasks',
        'prior knowledge of the organization (for example, if the organization has already been certified to another standard by the same certification body)',
        'high maturity of the management system in place',
        'high client preparedness for certification (for example, already certified or recognized by another 3rd party scheme)'
      ];
      const aimsDecreaseRows = [
        'Number of regulatory framework(s) within an AIMS scope',
        'Number of AI system(s) within an AIMS scope',
        'Number of third-party agreement(s) within AIMS scope',
        'Number of control(s) as documented in the statement of applicability (SoA) of an AIMS beyond ISO/IEC 42001:2023, Annex A, Table A.1',
        'the amount and extent of change relevant to the AIMS in accordance with ISO/IEC 17021-1:2015, 8.5.3 (For surveillance or re-certification audit)'
      ];
      const aimsIncreaseRows = [
        'Number of regulatory framework(s) within an AIMS scope',
        'Number of AI system(s) within an AIMS scope',
        'Number of high-risk or sensitive purpose (e.g. health; safety critical; affecting personal rights; etc.) AI system(s) within AIMS scope',
        'Number of third-party agreement(s) within AIMS scope',
        'Number of control(s) as documented in the statement of applicability (SoA) of an AIMS beyond ISO/IEC 42001:2023, Annex A, Table A.1',
        'the amount and extent of change relevant to the AIMS in accordance with ISO/IEC 17021-1:2015, 8.5.3 (For surveillance or re-certification audit)'
      ];

      const note = '(Note: Sum of Reduction Shall not Exceed 30%)';

      block.innerHTML =
        buildITSchemesFactorTable('Factors which can decrease audit time (QMS)', 'Potential decrease factors', 'qms_decrease', qmsDecreaseRows, 'Sum of decreased Mandays', note, true) +
        '<div class="my-3"></div>' +
        buildITSchemesFactorTable('Factors which can increase audit time (QMS)', 'Potential increase factors', 'qms_increase', qmsIncreaseRows, 'Sum of Increased Mandays', '', true) +
        '<div class="my-3"></div>' +
        buildITSchemesFactorTable('Factors which can decrease audit time (BCMS)', 'Potential decrease factors', 'bcms_decrease', bcmsDecreaseRows, 'Sum of decreased Mandays', note, false) +
        '<div class="my-3"></div>' +
        buildITSchemesFactorTable('Factors which can increase audit time (BCMS)', 'Potential increase factors', 'bcms_increase', bcmsIncreaseRows, 'Sum of Increased Mandays', '', false) +
        '<div class="my-3"></div>' +
        buildITSchemesFactorTable('Factors which can decrease audit time- (ISMS)', 'Potential decrease factors', 'isms_decrease', ismsDecreaseRows, 'Sum of decreased Mandays', note, false) +
        '<div class="my-3"></div>' +
        buildITSchemesFactorTable('Factors which can decrease audit time- (PIMS)', 'Potential Decrease factors', 'pims_decrease', pimsDecreaseRows, 'Sum of decreased Mandays', '', false) +
        '<div class="my-3"></div>' +
        buildITSchemesFactorTable('Factors which should be considered to increase audit time', 'Potential increase factors', 'isms_increase', ismsIncreaseRows, 'Sum of increased Mandays', '', false) +
        '<div class="my-3"></div>' +
        buildITSchemesFactorTable('Factors which can decrease audit time- (AIMS)', 'Potential Decrease factors', 'aims_decrease', aimsDecreaseRows, 'Sum of decreased Mandays', note, false) +
        '<div class="my-3"></div>' +
        buildITSchemesFactorTable('Factors which can increase audit time- (AIMS)', 'Potential increase factors', 'aims_increase', aimsIncreaseRows, 'Sum of increased Mandays', '', false);
      return block;
    }

    function ensureITISMSClassificationBlock() {
      let block = document.getElementById('it_isms_classification_factors_block');
      if (!block) {
        block = document.createElement('div');
        block.id = 'it_isms_classification_factors_block';
        block.className = 'table-responsive mt-3';
        block.innerHTML =
          '<h5 class="fw-bold mb-2">ISMS Specific: Classification of factors for calculating audit time</h5>' +
          '<table class="table table-bordered align-top mb-0">' +
          '<thead><tr><th style="width:21%;"></th><th colspan="3" class="text-center">Impact on effort</th></tr>' +
          '<tr><th>Factor (see C.3.5)</th><th class="text-center">Reduced effort</th><th class="text-center">Normal effort</th><th class="text-center">Increased effort</th></tr></thead>' +
          '<tbody>' +
          '<tr><td>a) complexity of the ISMS:<br><br>information security requirements [confidentiality, integrity and availability, (CIA)]<br><br><br>number of critical assets<br><br>number of processes and services</td>' +
          '<td>Only little sensitive or confidential information, low availability requirements [Up to 15%]<br><br><br>Few critical assets (in terms of CIA) [Up to 15%]<br><br>Only one key business process with few interfaces and few business units involved [Up to 15%]</td>' +
          '<td>Higher availability requirements or some sensitive/confidential information<br><br><br>Some critical assets<br>of critical assets<br><br>2-3 simple business processes with few interfaces and few business units involved</td>' +
          '<td>Higher amount of sensitive or confidential information (e.g. health, personally identifiable information, insurance, banking) or high availability requirements [Up to 15%]<br><br>Many critical assets [Up to 15%]<br><br>More than 2 complex processes with many interfaces and business units involved [Up to 15%]</td></tr>' +
          '<tr><td>b) the type(s) of business performed within the scope of the ISMS</td><td>Low risk business without regulatory requirements [Up to 15%]</td><td>High regulatory requirements</td><td>High risk business with (only) limited regulatory requirements [Up to 15%]</td></tr>' +
          '<tr><td>c) previously demonstrated performance of the ISMS</td><td>Recently certified [Up to 15%]<br>Not certified but ISMS fully implemented over several audit and improvement cycles, including documented internal audits, management reviews and effective continual improvement system [Up to 15%]</td><td>Recent surveillance audit<br>Not certified but partially implemented ISMS: some management system tools are available and implemented; some continual improvement processes are in place</td><td>No certification and no recent audits [Up to 15%]<br>ISMS is new and not fully established (e.g. lack of management system specific control mechanisms, immature continual improvement processes, ad hoc process execution) [Up to 15%]</td></tr>' +
          '<tr><td>extent and diversity of technology utilized in the implementation of the various components of the ISMS (e.g. number of different IT platforms, number of segregated networks)</td><td>Highly standardized environment with low diversity (few IT-platforms, servers, operating systems, databases, networks, etc.) [Up to 15%]</td><td>Standardized but diverse IT platforms, servers, operating systems, databases, networks</td><td>High diversity or complexity of IT (e.g. many different segments of networks, types of servers or databases, number of key applications) [Up to 15%]</td></tr>' +
          '<tr><td>extent of outsourcing and third-party arrangements used within the scope of the ISMS</td><td>No outsourcing and little dependency on suppliers, or [Up to 15%]<br>Well-defined, managed and monitored outsourcing arrangements [Up to 15%]<br>Outsourcer has a certified ISMS [Up to 15%]<br>Relevant independent assurance reports are available [Up to 15%]</td><td>Several partly managed outsourcing arrangements</td><td>High dependency on outsourcing or suppliers with large impact on important business activities or [Up to 15%]<br>Unknown amount or extent of outsourcing, or [Up to 15%]<br>Several unmanaged outsourcing arrangements</td></tr>' +
          '<tr><td>f) extent of information system development</td><td>No in-house system development [Up to 15%]</td><td>Use of standardized software platforms with complex configuration/parameterization<br>(Highly) customized software<br>Some development activities (in-house or outsourced)</td><td>Extensive internal software development activities with several ongoing projects for important business purpose [Up to 15%]</td></tr>' +
          '<tr><td>g) number of sites and number of disaster recovery (DR) sites</td><td>Low availability requirements and no or one DR site [Up to 15%]</td><td>Medium or high availability requirements and no or one DR site</td><td>High availability requirements e.g. 24/7 services [Up to 15%]<br>Several DR sites [Up to 15%]<br>Several data centres [Up to 15%]</td></tr>' +
          '<tr><td>h) the number and complexity of controls</td><td>Smaller than usual number of controls with some common control areas not included - e.g. no systems development controls or no physical controls [Up to 15%]</td><td>Typical number and complexity of controls</td><td>More than usual number of detailed and complex controls, e.g. many controls related to networking protocols or cryptography [Up to 15%]</td></tr>' +
          '<tr><td>for surveillance or re-certification audit: the amount and extent of change relevant to the ISMS in accordance with ISO/IEC 17021-1:2015, 8.5.3</td><td>No changes since last re-certification audit [Up to 15%]</td><td>Minor changes in scope or SoA of ISMS, e.g. some policies, documents<br>Minor changes in the factors above</td><td>Major changes in scope or SoA of ISMS, e.g. new processes, new business units, areas, risk assessment, management, methodology, policies, documentation, risk treatment [Up to 15%]<br>Major changes in the factors above [Up to 15%]</td></tr>' +
          '</tbody></table>';
      }
      return block;
    }

    function ensureITISMSPimsFactorsBlock() {
      let block = document.getElementById('it_isms_pims_factors_block');
      if (!block) {
        block = document.createElement('div');
        block.id = 'it_isms_pims_factors_block';
        block.className = 'table-responsive mt-3';
        block.innerHTML =
          '<h5 class="fw-bold mb-2">PIMS Specific: <span class="fs-6">FACTORS TO BE CONSIDERING FOR WHEN CALCULATION AUDIT DURATION</span></h5>' +
          '<table class="table table-bordered mb-3"><thead><tr><th class="text-center">Factors which should be considered to decrease audit time</th></tr></thead>' +
          '<tbody>' +
          '<tr><td>If an organization&#39;s is already certified to ISO 27701 or BS 10012 by a certification body accredited for ISO 27001, and with no major non-conformities in the last 3 years. <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>If the ISO 27701 Annex A &amp;/ or Annex B controls excluded will result in a significant reduction in the number of controls to be reviewed. <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>A small number of products and/ or services directly &amp; indirectly involved in processing PII. <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>A small number of unique data subjects per year for whom PII is processed (i.e. staff, customers, suppliers etc.). <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>A small number of unique data subjects per year for whom &#39;special category&#39; PII is processed. <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>A small proportion (%) of special category PII processed versus non- special category PII. <strong>[Up to 10%]</strong></td></tr>' +
          '</tbody></table>' +
          '<table class="table table-bordered mb-0"><thead><tr><th class="text-center">Factors which should be considered to increase audit time</th></tr></thead>' +
          '<tbody>' +
          '<tr><td>Complicated logistics involving more than one building in the scope of the PIMS; <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>Audit interviews and PIMS documentation in a different language to that spoken by the auditor(s). This may also require use of interpreter(s); <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>PIMS covers highly complex processes or relatively high number of unique activities; <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>A large number of products and/ or services directly &amp; indirectly involved in processing PII. <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>A large number of unique data subjects per year for whom PII is processed (i.e. staff, customers, suppliers etc.). <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>A large number of unique data subjects per year for whom &#39;special category&#39; PII is processed. <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>A large proportion (%) of special category PII processed versus non- special category PII <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>Applicability of multiple privacy regulations <strong>[Up to 10%]</strong></td></tr>' +
          '<tr><td>Multiple jurisdictions. <strong>[Up to 10%]</strong></td></tr>' +
          '</tbody></table>';
      }
      return block;
    }

    function setITISMSExtraBlocksVisible(visible) {
      const hidePimsFactorTables = isITPIMSStandardType();
      const itSchemesMode = isITSchemesStandardType();
      [
        ensureITISMSJustificationBlock(),
        ensureITISMSPiiBlock(),
        ensureITISMSPimsAuditTimeBlock(),
        ensureITISMSCertifiedAdditionalBlock(),
        ensureITISMSReviewBlock(),
        ensureITISMSIndependentVerificationBlock(),
        ensureITSMSDecreaseFactorsBlock(),
        ensureITSchemesQmsBcmsFactorsBlock(),
      ].forEach(function (block) {
        block.style.display = visible ? '' : 'none';
      });
      if (itSchemesMode) ensureITISMSJustificationBlock().style.display = 'none';
      ensureITSMSDecreaseFactorsBlock().style.display = (visible && itSchemesMode) ? '' : 'none';
      ensureITSchemesQmsBcmsFactorsBlock().style.display = (visible && itSchemesMode) ? '' : 'none';
      [
        ensureITISMSClassificationBlock(),
        ensureITISMSPimsFactorsBlock()
      ].forEach(function (block) {
        block.style.display = (visible && !hidePimsFactorTables && !itSchemesMode) ? '' : 'none';
      });
    }

    function refreshITISMSEffectivePersonnelRow() {
      const tbody = document.getElementById('personnel_tbody');
      if (!tbody) return;
      if (isITSchemesStandardType()) {
        const rows = [
          ['No. of Effective Personnel involved in Scope of ISMS', 'NA'],
          ['No. of Effective Personnel involved in Scope of PIMS', 'NA'],
          ['No. of Effective Personnel involved in Scope of QMS', 'NA'],
          ['No. of Effective Personnel involved in Scope of BCMS', 'NA'],
          ['No. of Effective Personnel involved in Scope of IT-SMS', '33'],
          ['No. of Effective Personnel involved in Scope of AIMS', 'NA']
        ];
        tbody.innerHTML = rows.map(function (row, index) {
          return '<tr>' +
            (index === 0 ? '<td rowspan="' + rows.length + '" style="width:42px;" class="text-center align-middle fw-bold">17.</td>' : '') +
            '<td class="text-start">' + row[0] + '</td>' +
            '<td colspan="2"><input type="text" class="form-control text-center personnel-actual" name="it_schemes_effective_personnel_' + index + '" value="' + row[1] + '"></td>' +
            '</tr>';
        }).join('');
        return;
      }
      const existing = document.querySelector('[name="it_isms_effective_personnel"]')?.value;
      const employees = document.querySelector('[name="no_of_employees"]')?.value || '';
      tbody.innerHTML =
        '<tr>' +
        '<td style="width:42px;" class="text-center fw-bold">16.</td>' +
        '<td class="text-start">No. of Effective Personnel involved in Scope of ISMS<br>No. of Effective Personnel involved in Scope of PIMS</td>' +
        '<td><input type="number" step="0.01" class="form-control text-center personnel-actual" name="it_isms_effective_personnel" value="' + escapeHtml(existing || employees || '') + '"></td>' +
        '<td style="display:none;"><input type="number" class="personnel-conv" value="0"></td>' +
        '</tr>';
      tbody.querySelectorAll('.personnel-actual, .personnel-conv').forEach(function (inp) {
        inp.addEventListener('input', calculatePersonnelTotals);
      });
    }

    function moveNodeBefore(node, referenceNode) {
      if (node && referenceNode && referenceNode.parentNode) {
        referenceNode.parentNode.insertBefore(node, referenceNode);
      }
    }

    function placeITISMSPoints13To21(initial, increase, effective) {
      const anchor = document.getElementById('client_docs_title') || increase.title || effective.block;
      if (!anchor?.parentNode) return;

      const itSchemesMode = isITSchemesStandardType();
      refreshITISMSEffectivePersonnelRow();
      const justBlock = ensureITISMSJustificationBlock();
      const piiBlock = ensureITISMSPiiBlock();
      const pimsAuditTimeBlock = ensureITISMSPimsAuditTimeBlock();
      const certifiedAdditionalBlock = ensureITISMSCertifiedAdditionalBlock();
      const reviewBlock = ensureITISMSReviewBlock();
      const independentVerificationBlock = ensureITISMSIndependentVerificationBlock();
      const itSmsDecreaseBlock = itSchemesMode ? ensureITSMSDecreaseFactorsBlock() : null;
      const qmsBcmsFactorsBlock = itSchemesMode ? ensureITSchemesQmsBcmsFactorsBlock() : null;
      const classificationBlock = isITPIMSStandardType() ? null : ensureITISMSClassificationBlock();
      const pimsFactorsBlock = isITPIMSStandardType() ? null : ensureITISMSPimsFactorsBlock();
      const afterReviewBlock = document.querySelector('.b012-it-bcms-after-review');

      const orderedNodes = [
        initial.title,
        initial.block,
        increase.title,
        increase.block,
        itSchemesMode ? null : justBlock,
        effective.title,
        effective.block,
        piiBlock,
        pimsAuditTimeBlock,
        certifiedAdditionalBlock,
        reviewBlock,
        independentVerificationBlock,
        itSmsDecreaseBlock,
        qmsBcmsFactorsBlock,
        classificationBlock,
        pimsFactorsBlock,
        afterReviewBlock
      ].filter(Boolean);

      orderedNodes.forEach(function (node) {
        moveNodeBefore(node, anchor);
      });

      setITISMSExtraBlocksVisible(true);
    }

    function applyITBCMSSectionOrder(itMode) {
      const effective = getSectionPair('effective_personnel_title', 'effective_personnel_table');
      const reduction = getSectionPair('reduction_justifications_title', 'reduction_justifications_table');
      const increase = getSectionPair('increase_justifications_title', 'increase_justifications_table');
      const offsite = getSectionPair('it_offsite_audit_title', 'it_offsite_audit_block');
      const initial = getSectionPair('initial_quoted_mandays_title', 'initial_quoted_mandays_table');
      const clientDocsTitle = document.getElementById('client_docs_title');

      if (!itBcmsOriginalOrder && effective.title && reduction.title && increase.title && initial.title) {
        itBcmsOriginalOrder = true;
      }

      if (itMode) {
        const appendix = document.querySelector('.b012-it-appendix-a');
        if (isITISMSStandardType()) {
          placeITISMSPoints13To21(initial, increase, effective);
        } else {
          setITISMSExtraBlocksVisible(false);
          if (effective.title) moveSectionPairBefore(increase, effective.title);
          if (effective.title) moveSectionPairBefore(offsite, effective.title);
          if (clientDocsTitle) moveSectionPairBefore(initial, clientDocsTitle);
        }
        if (appendix) moveSectionPairAfter(reduction, appendix);
        return;
      }

      if (reduction.title) moveSectionPairBefore(effective, reduction.title);
      if (increase.title) moveSectionPairBefore(reduction, increase.title);
      if (clientDocsTitle) moveSectionPairBefore(increase, clientDocsTitle);
      if (clientDocsTitle) moveSectionPairBefore(initial, clientDocsTitle.nextElementSibling || clientDocsTitle);
      setITISMSExtraBlocksVisible(false);
    }

    function applyMDQMSSectionOrder(mdqmsMode) {
      if (!mdqmsMode) return;
      const mdqmsOffsite = getSectionPair('mdqms_offsite_audit_title', 'mdqms_offsite_audit_block');
      const initial = document.getElementById('initial_quoted_mandays_title');
      if (initial) moveSectionPairBefore(mdqmsOffsite, initial);
    }

    function captureSection19Default() {
      if (!section19DefaultMarkup.table) {
        const table = document.getElementById('initial_quoted_mandays_table');
        if (table) section19DefaultMarkup.table = table.innerHTML;
      }
    }

    function renderFoodSection19Table() {
      const table = document.getElementById('initial_quoted_mandays_table');
      if (!table) return;
      table.innerHTML =
        '<thead>' +
        '<tr class="bg-light">' +
        '<th colspan="2" id="initial_mandays_basis_title">Man days as per Table B.1</th>' +
        '<th colspan="2">Quoted Man days</th>' +
        '</tr>' +
        '</thead>' +
        '<tbody>' +
        '<tr>' +
        '<td rowspan="2" class="bg-light align-middle">Initial</td>' +
        '<td rowspan="2" class="align-middle"><input type="text" class="form-control text-center" id="initial_md_total" readonly></td>' +
        '<td class="bg-light">Stage 1</td>' +
        '<td><input type="text" class="form-control text-center" name="quoted_pra" id="quoted_pra"></td>' +
        '</tr>' +
        '<tr>' +
        '<td class="bg-light">Stage 2</td>' +
        '<td><input type="text" class="form-control text-center" name="quoted_ra" id="quoted_ra"></td>' +
        '</tr>' +
        '<tr>' +
        '<td class="bg-light">SA</td>' +
        '<td><input type="text" class="form-control text-center" id="initial_sa" readonly></td>' +
        '<td class="bg-light">SA</td>' +
        '<td><input type="text" class="form-control text-center" name="quoted_sa" id="quoted_sa"></td>' +
        '</tr>' +
        '<tr>' +
        '<td class="bg-light">REA</td>' +
        '<td><input type="text" class="form-control text-center" id="initial_rea" readonly></td>' +
        '<td class="bg-light">REA</td>' +
        '<td><input type="text" class="form-control text-center" name="quoted_rea" id="quoted_rea"></td>' +
        '</tr>' +
        '</tbody>';
    }

    function renderITBCMSSection17Table(stdType) {
      const table = document.getElementById('initial_quoted_mandays_table');
      if (!table) return;
      if (isITSchemesStandardType(stdType)) {
        table.innerHTML =
          '<thead>' +
          '<tr class="bg-light"><th style="width:42px;">S No.</th><th>DESCRIPTION</th><th colspan="2">Contract/Post Contract</th></tr>' +
          '</thead>' +
          '<tbody>' +
          '<tr><td rowspan="4" class="text-center align-middle fw-bold">13.</td><td rowspan="4" class="text-start fw-bold">' + getITStandardConfig(stdType).mandayBasis + '</td><td colspan="2" class="text-center fw-bold">Quoted Man days</td></tr>' +
          '<tr><td class="text-start fw-bold">PRA &amp; RA</td><td><div class="d-flex gap-2 align-items-center"><span>PRA</span><input type="text" class="form-control form-control-sm text-center" name="quoted_pra" id="quoted_pra" value="NA"><span>RA</span><input type="text" class="form-control form-control-sm text-center" name="quoted_ra" id="quoted_ra" value="NA"></div><input type="hidden" id="initial_md_total"></td></tr>' +
          '<tr><td class="text-start fw-bold">SA</td><td><div class="d-flex gap-2 align-items-center"><span>SA</span><input type="text" class="form-control form-control-sm text-center" name="quoted_sa" id="quoted_sa" value="NA"></div><input type="hidden" id="initial_sa"></td></tr>' +
          '<tr><td class="text-start fw-bold">REA</td><td><div class="d-flex gap-2 align-items-center"><span>REA</span><input type="text" class="form-control form-control-sm text-center" name="quoted_rea" id="quoted_rea" value="NA"></div><input type="hidden" id="initial_rea"></td></tr>' +
          '</tbody>';
        return;
      }
      if (isITISMSStandardType(stdType)) {
        table.innerHTML =
          '<thead>' +
          '<tr class="bg-light"><th style="width:42px;"></th><th colspan="2">Mandays as per Annex B of ISO/IEC 27006 &amp; as per PS 9.1.4 of ISO 27006-2</th><th colspan="2">Quoted Man days</th></tr>' +
          '</thead>' +
          '<tbody>' +
          '<tr><td rowspan="4" class="text-center align-middle fw-bold">13</td><td class="bg-light">Initial</td><td><input type="text" class="form-control text-center" id="initial_md_total" readonly></td><td class="bg-light">PRA</td><td><input type="text" class="form-control text-center" name="quoted_pra" id="quoted_pra"></td></tr>' +
          '<tr><td class="bg-light"></td><td></td><td class="bg-light">RA</td><td><input type="text" class="form-control text-center" name="quoted_ra" id="quoted_ra"></td></tr>' +
          '<tr><td class="bg-light">SA</td><td><input type="text" class="form-control text-center" id="initial_sa" readonly></td><td class="bg-light">SA</td><td><input type="text" class="form-control text-center" name="quoted_sa" id="quoted_sa"></td></tr>' +
          '<tr><td class="bg-light">REA</td><td><input type="text" class="form-control text-center" id="initial_rea" readonly></td><td class="bg-light">REA</td><td><input type="text" class="form-control text-center" name="quoted_rea" id="quoted_rea"></td></tr>' +
          '</tbody>';
        return;
      }
      const basisTitle = isITISMSStandardType(stdType)
        ? 'Mandays as per Annex B of ISO/IEC 27006 &amp; as per PS 9.1.4 of ISO 27006-2'
        : 'Man days';
      table.innerHTML =
        '<thead>' +
        '<tr class="bg-light"><th colspan="2">' + basisTitle + '</th><th colspan="2">Quoted Man days</th></tr>' +
        '</thead>' +
        '<tbody>' +
        '<tr>' +
        '<td class="bg-light">Initial</td>' +
        '<td><input type="text" class="form-control text-center" id="initial_md_total" readonly></td>' +
        '<td class="bg-light">PRA</td>' +
        '<td><input type="text" class="form-control text-center" name="quoted_pra" id="quoted_pra"></td>' +
        '</tr>' +
        '<tr>' +
        '<td class="bg-light"></td>' +
        '<td></td>' +
        '<td class="bg-light">RA</td>' +
        '<td><input type="text" class="form-control text-center" name="quoted_ra" id="quoted_ra"></td>' +
        '</tr>' +
        '<tr>' +
        '<td class="bg-light">SA</td>' +
        '<td><input type="text" class="form-control text-center" id="initial_sa" readonly></td>' +
        '<td class="bg-light">SA</td>' +
        '<td><input type="text" class="form-control text-center" name="quoted_sa" id="quoted_sa"></td>' +
        '</tr>' +
        '<tr>' +
        '<td class="bg-light">REA</td>' +
        '<td><input type="text" class="form-control text-center" id="initial_rea" readonly></td>' +
        '<td class="bg-light">REA</td>' +
        '<td><input type="text" class="form-control text-center" name="quoted_rea" id="quoted_rea"></td>' +
        '</tr>' +
        '</tbody>';
    }

    function renderMDRSection20Table() {
      const table = document.getElementById('initial_quoted_mandays_table');
      if (!table) return;
      table.innerHTML =
        '<thead>' +
        '<tr class="bg-light"><th>Man days</th><th colspan="3">Quoted Man-days</th></tr>' +
        '</thead>' +
        '<tbody>' +
        '<tr><td class="bg-light">TRA &amp; OA</td><td><input type="text" class="form-control text-center" id="initial_md_total" name="mdr_total_tra_oa" placeholder="0.00 MD"></td><td class="bg-light">TRA</td><td><input type="text" class="form-control text-center" name="quoted_pra" id="quoted_pra" placeholder="0.00 MD"></td></tr>' +
        '<tr><td class="bg-light">TRA</td><td><input type="text" class="form-control text-center" name="mdr_tra_repeat" placeholder="0.00 MD"></td><td class="bg-light">OA</td><td><input type="text" class="form-control text-center" name="quoted_ra" id="quoted_ra" placeholder="0.00 MD"></td></tr>' +
        '<tr><td class="bg-light">OA</td><td><input type="text" class="form-control text-center" name="mdr_oa_repeat" placeholder="0.00 MD"></td><td class="bg-light">Report writing</td><td><input type="text" class="form-control text-center" name="quoted_sa" id="quoted_sa" placeholder="0.00 MD"></td></tr>' +
        '</tbody>';
    }

    function configureSection19Table(stdType) {
      captureSection19Default();
      const table = document.getElementById('initial_quoted_mandays_table');
      if (!table) return;
      if (isFoodSchemeType(stdType)) {
        renderFoodSection19Table();
      } else if (isMDRStandardType(stdType)) {
        renderMDRSection20Table();
      } else if (isITStandardType(stdType)) {
        renderITBCMSSection17Table(stdType);
      } else if (section19DefaultMarkup.table) {
        table.innerHTML = section19DefaultMarkup.table;
      }
    }

    function updateFoodMandayCategory() {
      const categoryInput = document.getElementById('food_note_category');
      if (!categoryInput) return;
      categoryInput.value = isFoodSchemeType() ? (document.querySelector('[name="iaf_code_technical_area"]')?.value || '') : '';
    }

    function formatFoodNoteValue(value) {
      const parsed = parseFloat(value);
      return Number.isFinite(parsed) ? parsed.toFixed(2) : '0.00';
    }

    function updateFoodDsFormula() {
      const formula = document.getElementById('food_note_ds_formula_text');
      const td = formatFoodNoteValue(getVal('food_note_td'));
      const th = formatFoodNoteValue(getVal('food_note_th'));
      const tfte = formatFoodNoteValue(getVal('food_note_tfte'));
      const total = formatFoodNoteValue(getVal('food_note_ds_total') || (parseFloat(td) + parseFloat(th) + parseFloat(tfte)));

      if (formula) formula.textContent = [td, th, tfte].join('+');
      [
        ['food_note_td_display', td],
        ['food_note_th_display', th],
        ['food_note_tfte_display', tfte],
        ['food_note_ds_total_display', total]
      ].forEach(function ([id, value]) {
        const el = document.getElementById(id);
        if (el) el.textContent = value;
      });
    }

    function attachFoodMandayNoteListeners() {
      ['food_note_td', 'food_note_th', 'food_note_tfte', 'food_note_ds_total'].forEach(function (name) {
        const field = document.querySelector('[name="' + name + '"]');
        if (field && !field.dataset.foodNoteListenerAttached) {
          field.addEventListener('input', updateFoodDsFormula);
          field.dataset.foodNoteListenerAttached = 'true';
        }
      });
    }

    function getFoodMandayNotesData() {
      return {
        category: getVal('food_note_category'),
        reference: 'Point B.3.2 of ISO 22003-1:2022',
        td: getVal('food_note_td'),
        th: getVal('food_note_th'),
        tfte: getVal('food_note_tfte'),
        ds_formula: document.getElementById('food_note_ds_formula_text')?.textContent || '',
        ds_total: getVal('food_note_ds_total'),
        fssc_value: getVal('food_note_fssc_value'),
        fssc_reference: 'Ds+ TFSSC (*Reference 4.3.1 FSSC 22000 Scheme - Food Safety Management System Certification)',
        additional_notes: getVal('food_additional_justification_notes')
      };
    }

    function applyFoodMandayNotesData(notes) {
      if (!notes || typeof notes !== 'object') return;
      [
        ['food_note_category', notes.category],
        ['food_note_td', notes.td],
        ['food_note_th', notes.th],
        ['food_note_tfte', notes.tfte],
        ['food_note_ds_total', notes.ds_total],
        ['food_note_fssc_value', notes.fssc_value],
        ['food_additional_justification_notes', notes.additional_notes]
      ].forEach(function ([name, value]) {
        const el = document.querySelector('[name="' + name + '"]') || document.getElementById(name);
        if (el && value !== undefined && value !== null) el.value = value;
      });
      updateFoodMandayCategory();
      updateFoodDsFormula();
    }

    function renumberContractReviewRows() {
      const table = document.getElementById('iso_review_table');
      if (table?.dataset.b012MdrRendered === '1') return;
      const rows = document.querySelectorAll('#iso_review_table tbody tr');
      let serial = 1;
      rows.forEach(function (row) {
        if (row.style.display === 'none') return;
        if (row.cells && row.cells.length) {
          row.cells[0].textContent = String(serial);
          serial += 1;
        }
      });
    }

    function applyITHeaderFormatting(itMode) {
      const tableIds = [
        'standard_status_table',
        'iso_review_table',
        'reduction_justifications_table',
        'increase_justifications_table',
        'effective_personnel_table'
      ];
      tableIds.forEach(function (tableId) {
        document.querySelectorAll('#' + tableId + ' thead th').forEach(function (th) {
          if (itMode) {
            th.style.setProperty('background', 'linear-gradient(180deg, #3b82f6 0%, #1d4ed8 100%)', 'important');
            th.style.setProperty('background-color', '#2563eb', 'important');
            th.style.setProperty('color', '#ffffff', 'important');
            th.style.setProperty('border-color', 'rgba(255, 255, 255, 0.18)', 'important');
            th.style.setProperty('font-weight', '800', 'important');
          } else {
            th.style.removeProperty('background');
            th.style.removeProperty('background-color');
            th.style.removeProperty('color');
            th.style.removeProperty('border-color');
            th.style.removeProperty('font-weight');
          }
        });
      });
    }

    function applyMDRHeaderLabels(mdrMode) {
      const labels = {
        company_name_label: 'Company Name',
        client_permanent_no_label: mdrMode ? 'File Number' : 'Client Permanent No.',
        management_standard_label: mdrMode ? 'Standard/Regulation' : 'Management Standard',
        location_label: mdrMode ? 'Address' : 'Location',
        approximate_pra_date_label: mdrMode ? 'Approximate Technical Review (Forth Schedule) Date' : 'Approximate PRA Date',
        ra_date_label: mdrMode ? 'Approximate Onsite Assessment (Fifth Schedule) Date' : 'RA Date',
        scope_label: mdrMode ? 'Scope / Medical Devices' : 'Scope'
      };
      Object.keys(labels).forEach(function (id) {
        const label = document.getElementById(id);
        if (label) label.textContent = labels[id];
      });
    }

    function applyMDRStandardRegulationValue(mdrMode) {
      if (!mdrMode) return;
      setValue('management_standard', MDR_STANDARD_REGULATION, true);
      setValue('standard', MDR_STANDARD_REGULATION, true);
    }

    function applyStandardTypeMode(stdType) {
      const foodMode = isFoodSchemeType(stdType);
      const mdqmsMode = isMDQMSStandardType(stdType);
      const mdrMode = isMDRStandardType(stdType);
      const itMode = isITStandardType(stdType);
      const itSchemesMode = isITSchemesStandardType(stdType);
      const itConfig = getITStandardConfig(stdType);
      document.querySelector('.b012-page')?.classList.toggle('b012-it-format', itMode);
      document.getElementById('field')?.classList.toggle('b012-it-format', itMode);
      document.querySelector('.b012-page')?.classList.toggle('b012-mdqms-format', mdqmsMode);
      document.querySelector('.b012-page')?.classList.toggle('b012-mdr-format', mdrMode);
      applyITHeaderFormatting(itMode);
      applyMDRHeaderLabels(mdrMode);
      applyMDRStandardRegulationValue(mdrMode);
      setElementVisible('#standard_status_section', !mdrMode);
      configureISMSContractReviewRows(stdType);
      renderMDRContractReviewTable(mdrMode);
      setReviewRowLabel('iaf_code_technical_area', itMode ? itConfig.technicalAreaLabel : (foodMode ? 'Category Code Applicable' : ((mdqmsMode || mdrMode) ? 'Technical Area / Code' : 'IAF Code/ Technical Area Applicable')));
      setReviewRowLabel('process_complexity', itMode ? 'Business Complexity' : ((mdqmsMode || mdrMode) ? 'Risk Class' : 'Process Complexity'));
      const teamTitle = document.querySelector('.team-selection-title');
      if (teamTitle) teamTitle.textContent = itMode || mdqmsMode || mdrMode ? 'Assessors ( Internal/External ) / Technical Expert with code ( Int./Ext. )' : 'Team Leader, Team Members, Technical Expert & Observer';
      setReviewRowVisible('nace_02_code', !foodMode && !mdqmsMode && !mdrMode && !itMode);
      setReviewRowVisible('statutory_requirements', !itMode);
      setReviewRowVisible('non_applicable_requirements', !itMode);
      setReviewRowVisible('shift_exclusion_justification', !itMode);
      setReviewRowVisible('process_complexity', !itSchemesMode);
      const categoryInput = document.querySelector('[name="iaf_code_technical_area"]');
      if (categoryInput) categoryInput.placeholder = itMode ? itConfig.businessSectorPlaceholder : (foodMode ? 'e.g. J' : ((mdqmsMode || mdrMode) ? 'e.g. MDR 2017 / Technical Area Code' : ''));
      setContractTableHeaderMode(itMode);
      setITBCMSModeVisibility(itMode);
      applyITSchemeText(stdType);
      document.querySelectorAll('.b012-it-schemes-date-field').forEach(function (field) {
        setDisplayState(field, itSchemesMode, 'block');
      });
      const cpnLabel = document.getElementById('client_permanent_no_label');
      if (cpnLabel && !itSchemesMode) cpnLabel.textContent = 'Client Permanent No.';
      applyITSchemesContractReviewLayout(itSchemesMode);
      applyITBCMSSectionOrder(itMode);
      updateFoodSchemeReference(stdType);
      renderEffectivePersonnelTableStructure();
      configureSection19Table(stdType);
      configureAppendixBMode(stdType);
      configureAppendixCMode(stdType);
      configureAppendixDMode(stdType);
      attachFoodMandayNoteListeners();
      updateFoodMandayCategory();
      updateFoodDsFormula();
      renumberContractReviewRows();
      const ismsMode = isITISMSStandardType(stdType);
      setSectionTitle('#effective_personnel_title', itMode ? (ismsMode ? '16. No. of Effective Personnel involved in Scope of ISMS / PIMS' : '16. No. of Effective personnel') : (foodMode ? '16. No. of Effective personnel' : (mdqmsMode ? '16. No. of Effective personnel' : '17. No. of Effective personnel')));
      setSectionTitle('#reduction_justifications_title', itMode ? 'Table for Reduction against justifications:' : (foodMode ? '17. Detailed Reduction Against Justification' : (mdqmsMode ? '17. Detailed Reduction Against Justifications' : (mdrMode ? '15. Detailed Reduction Against Justifications' : '18. Detailed Reduction Against Justification'))));
      setSectionTitle('#increase_justifications_title', itMode ? (ismsMode ? '14. B072 Complexity Grading' : "14. Detailed Increased MD's Against Justifications (Please refer Note for Calculation)") : (foodMode ? "18. Detailed Increased MD's Against Justifications" : (mdqmsMode ? "18. Detailed Increased MD's Against Justifications" : (mdrMode ? "16. Detailed Increased MD's Against Justifications" : "19. Detailed Increased MD's Against Justifications"))));
      setSectionTitle('#manday_summary_title', foodMode ? '19. Manday Calculation Summary' : 'Manday Calculation Summary');
      setSectionTitle('#initial_quoted_mandays_title', itMode ? (ismsMode ? '13. Mandays / Quoted Man days' : '17. Man days / Quoted Man days') : (foodMode ? '19. Man days as per Table B.1 / Quoted Man days' : (mdqmsMode ? '20. Man days as per Table / Quoted Man days' : (mdrMode ? '20. Man days / Quoted Man-days' : '21. Initial vs Quoted Mandays Breakdown'))));
      setSectionTitle('#review_verification_title', itMode ? '18-19. Review and Verification' : (foodMode ? '20 Review and Verification' : (mdqmsMode ? '21. Review and Verification' : (mdrMode ? '18-19. Review and Verification' : '22 Review and Verification'))));
      setSectionTitle('#initial_mandays_basis_title', foodMode ? 'Man days as per Table B.1' : (mdqmsMode ? 'Man days as per Table' : (mdrMode ? 'TRA & OA' : (itMode ? itConfig.mandayBasis : 'Initial Mandays (IAF MD5)'))));
      setSectionTitle('#reviewer_code_complexity_label', itMode ? itConfig.reviewerLabel : (foodMode ? 'Reviewer Category Code/Complexity' : (mdqmsMode ? 'NACE/IAF Code/Technical Area/ Category Code of Reviewer (In case of high Complexity)' : (mdrMode ? 'Technical Area / Code of Reviewer' : 'Reviewer NACE/IAF Code/Complexity'))));
      setElementVisible('#effective_personnel_title', !isITISMSStandardType(stdType) && !mdrMode);
      setElementVisible('#effective_personnel_table', !isITISMSStandardType(stdType) && !mdrMode);
      setTableSectionVisible('#reduction_justifications_title', '#reduction_justifications_table', !isITISMSStandardType(stdType) && !mdrMode);
      setTableSectionVisible('#increase_justifications_title', '#increase_justifications_table', !isITISMSStandardType(stdType) && !mdrMode);
      setTableSectionVisible('#initial_quoted_mandays_title', '#initial_quoted_mandays_table', !isITISMSStandardType(stdType) && !mdrMode);
      setElementVisible('#review_verification_title', !isITISMSStandardType(stdType) && !mdrMode);
      const reviewRow = document.getElementById('review_verification_title')?.nextElementSibling;
      if (reviewRow) reviewRow.style.display = (isITISMSStandardType(stdType) || mdrMode) ? 'none' : '';
      setElementVisible('#client_docs_title', !foodMode && !mdqmsMode && !mdrMode && !itMode);
      setElementVisible('#client_docs_table', !foodMode && !mdqmsMode && !mdrMode && !itMode);
      setElementVisible('#manday_summary_title', !foodMode && !mdqmsMode && !mdrMode && !itMode);
      setElementVisible('#manday_summary_table', !foodMode && !mdqmsMode && !mdrMode && !itMode);
      setElementVisible('#qeo_justification_notes_block', !foodMode && !mdqmsMode && !mdrMode && !itMode);
      setElementVisible('#food_manday_notes_block', foodMode);
      setSectionTitle('#mdqms_offsite_audit_title', mdrMode ? '17. Offsite Audit Planning and Reporting' : '19. Offsite audit Planning & Reporting');
      setElementVisible('#mdqms_offsite_audit_title', mdqmsMode);
      setElementVisible('#mdqms_offsite_audit_block', mdqmsMode);
      setElementVisible('#mdqms_justification_notes_block', mdqmsMode);
      applyMDQMSSectionOrder(mdqmsMode);
      attachMDQMSAppendixReductionListeners();
      attachMDQMSAppendixIncreaseListeners();
      setReviewAtHoFixedName();
      if (document.querySelector('#summary_thead th')) runSummaryCalculations();
    }

    function attachJustificationListeners() {
      document.querySelectorAll('#reduction_justifications_table input, #increase_justifications_table input')
        .forEach(function (input) {
          if (input._b012JustificationListener) {
            input.removeEventListener('input', input._b012JustificationListener);
          }
          input._b012JustificationListener = function () {
            calculateTableTotals(this.closest('table').id);
          };
          input.addEventListener('input', input._b012JustificationListener);
        });
    }

    function calculateMDQMSAppendixTotals(type) {
      const columns = ['central', 'location1', 'location2', 'location3'];
      const inputClass = type === 'increase' ? 'mdqms-appendix-increase-input' : 'mdqms-appendix-reduction-input';
      const dataAttr = type === 'increase' ? 'data-mdqms-increase-col' : 'data-mdqms-reduction-col';
      columns.forEach(function (column) {
        const total = Array.from(document.querySelectorAll('.' + inputClass + '[' + dataAttr + '="' + column + '"]'))
          .reduce(function (sum, input) {
            return sum + (parseFloat(input.value) || 0);
          }, 0);
        const totalInput = document.querySelector('[name="mdqms_' + type + '_sum_' + column + '"]');
        if (totalInput) totalInput.value = total.toFixed(2);
      });
    }

    function calculateMDQMSAppendixReductionTotals() {
      calculateMDQMSAppendixTotals('reduction');
    }

    function calculateMDQMSAppendixIncreaseTotals() {
      calculateMDQMSAppendixTotals('increase');
    }

    function attachMDQMSAppendixReductionListeners() {
      document.querySelectorAll('.mdqms-appendix-reduction-input').forEach(function (input) {
        if (input._b012MDQMSReductionListener) {
          input.removeEventListener('input', input._b012MDQMSReductionListener);
        }
        input._b012MDQMSReductionListener = calculateMDQMSAppendixReductionTotals;
        input.addEventListener('input', input._b012MDQMSReductionListener);
      });
      calculateMDQMSAppendixReductionTotals();
    }

    function attachMDQMSAppendixIncreaseListeners() {
      document.querySelectorAll('.mdqms-appendix-increase-input').forEach(function (input) {
        if (input._b012MDQMSIncreaseListener) {
          input.removeEventListener('input', input._b012MDQMSIncreaseListener);
        }
        input._b012MDQMSIncreaseListener = calculateMDQMSAppendixIncreaseTotals;
        input.addEventListener('input', input._b012MDQMSIncreaseListener);
      });
      calculateMDQMSAppendixIncreaseTotals();
    }

    function calculateTableTotals(tableId) {
      const table = document.getElementById(tableId);
      if (!table) return;

      const keys = Array.from(table.querySelectorAll('tbody input[data-col]'))
        .map(function (inp) { return inp.dataset.col; })
        .filter(function (key, index, arr) { return key && arr.indexOf(key) === index; });
      const totals = {};
      keys.forEach(function (key) { totals[key] = 0; });

      table.querySelectorAll('tbody tr').forEach(function (row) {
        keys.forEach(function (k) {
          const inp = row.querySelector('[data-col="' + k + '"]');
          if (inp) totals[k] += parseFloat(inp.value) || 0;
        });
      });

      const prefix = tableId.startsWith('reduction') ? 'reduction' : 'increase';
      keys.forEach(function (k) {
        const cell = document.getElementById(prefix + '_total_' + k);
        if (cell) cell.textContent = (totals[k] || 0).toFixed(2);
      });

      runSummaryCalculations();
    }

    // ----------------------------------------------------------------
    // MANDAY SUMMARY TABLE (dynamically built per selected standards)
    // ----------------------------------------------------------------

    function renderMandaySummary(leadData) {
      const selectedStdType = getCurrentStandardType();
      const b001 = getB001Content(leadData, selectedStdType);
      const b001Base = getB001BaseContent(leadData, b001, selectedStdType);
      const standards = getStandardNamesForType(leadData, selectedStdType, b001);
      const b001TotalPersonnel = extractNumericText(getB001HeaderAnswerByQuestion(b001Base, ['Total No. of Personnel']));
      const personnel = parseInt(b001TotalPersonnel || b001Base.header?.Answers?.Key22) || 0;
      const complexity = document.getElementById('process_complexity_input')?.value || '';

      const thead = document.getElementById('summary_thead');
      const tbody = document.getElementById('summary_tbody');
      if (!thead || !tbody) return;

      thead.innerHTML =
        '<tr><th class="b012-text-start">Description</th>' +
        standards.map(function (s) { return '<th>' + s + '</th>'; }).join('') +
        '<th>Total Mandays</th></tr>';

      const rows = [
        { label: isFoodSchemeType(selectedStdType) ? 'Mandays as per ISO 22003-1:2022' : (isMDQMSStandardType(selectedStdType) ? 'Man days as per Table' : (isITStandardType(selectedStdType) ? getITStandardConfig(selectedStdType).mandayBasis : 'Mandays as per IAF MD5:2023')), prefix: 'md5_', id: 'total_md5_row' },
        { label: 'Increased Mandays', prefix: 'inc_', id: 'total_inc_row' },
        { label: 'Decreased Mandays', prefix: 'dec_', id: 'total_dec_row' }
      ];

      let tbodyHtml = rows.map(function (r) {
        let rowHtml = '<tr><td class="b012-text-start">' + r.label + '</td>';
        standards.forEach(function (std) {
          rowHtml += '<td><input type="number" class="form-control form-control-sm summary-cell" name="' +
            r.prefix + std + '" value=""></td>';
        });
        return rowHtml + '<td id="' + r.id + '" class="fw-bold"></td></tr>';
      }).join('');

      // After-justification row
      tbodyHtml += '<tr class="bg-light fw-bold"><td class="b012-text-start">Mandays after Justification</td>' +
        standards.map(function (std) {
          return '<td class="after-val" data-std="' + std + '"></td>';
        }).join('') +
        '<td id="grand_total_after"></td></tr>';

      // Offsite / Synergy / Final
      tbodyHtml +=
        '<tr><td colspan="' + (standards.length + 1) + '" class="b012-text-start">Offsite Audit Plan &amp; Report (upto 20%)</td>' +
        '<td><input type="number" class="form-control form-control-sm summary-input" name="offsite_audit_val" value=""></td></tr>' +
        '<tr><td colspan="' + (standards.length + 1) + '" class="b012-text-start">Synergy (max reduction 20%)</td>' +
        '<td><input type="number" class="form-control form-control-sm summary-input" name="synergy_val" value=""></td></tr>' +
        '<tr class="bg-dark text-white fw-bold"><td colspan="' + (standards.length + 1) + '" class="b012-text-start">Total Mandays</td>' +
        '<td id="final_total_mandays"></td></tr>';

      tbody.innerHTML = tbodyHtml;

      // Attach listeners to newly created cells
      document.querySelectorAll('.summary-cell, .summary-input').forEach(function (inp) {
        inp.addEventListener('input', runSummaryCalculations);
      });
    }

    function runSummaryCalculations() {
      const stdHeaders = Array.from(document.querySelectorAll('#summary_thead th')).slice(1, -1);
      if (!stdHeaders.length) return;

      let grandTotalAfter = 0, totalIAF = 0, totalInc = 0, totalDec = 0;

      stdHeaders.forEach(function (th) {
        const stdName = th.textContent.trim();
        const key = getInternalKey(stdName);

        const iaf = parseFloat(document.querySelector('[name="md5_' + stdName + '"]')?.value) || 0;

        const inc = parseFloat(document.getElementById('increase_total_' + key)?.textContent) || 0;
        const incInp = document.querySelector('[name="inc_' + stdName + '"]');
        if (incInp) incInp.value = inc.toFixed(2);

        const dec = parseFloat(document.getElementById('reduction_total_' + key)?.textContent) || 0;
        const decInp = document.querySelector('[name="dec_' + stdName + '"]');
        if (decInp) decInp.value = dec.toFixed(2);

        const after = (iaf + inc) - dec;
        const afterCell = document.querySelector('.after-val[data-std="' + stdName + '"]');
        if (afterCell) afterCell.textContent = after.toFixed(2);

        totalIAF += iaf;
        totalInc += inc;
        totalDec += dec;
        grandTotalAfter += after;
      });

      const setTextContent = function (id, val) {
        const el = document.getElementById(id);
        if (el) el.textContent = val;
      };

      setTextContent('total_md5_row', totalIAF.toFixed(2));
      setTextContent('total_inc_row', totalInc.toFixed(2));
      setTextContent('total_dec_row', totalDec.toFixed(2));
      setTextContent('grand_total_after', grandTotalAfter.toFixed(2));

      const offsite = parseFloat(document.querySelector('[name="offsite_audit_val"]')?.value) || 0;
      const synergy = parseFloat(document.querySelector('[name="synergy_val"]')?.value) || 0;
      const finalTotal = (grandTotalAfter - synergy) + offsite;

      setTextContent('final_total_mandays', finalTotal.toFixed(2));
    }

    function getMandayRuleTypeForStandard(stdName) {
      const text = String(stdName || '').toUpperCase();
      if (text.includes('13485') || text.includes('MDQMS') || text.includes('MD-QMS') || text.includes('MEDICAL DEVICE')) return 'mdqms';
      if (text.includes('9001') || text.includes('QMS')) return 'qms';
      if (text.includes('14001') || text.includes('EMS')) return 'ems';
      if (text.includes('45001') || text.includes('OHSMS') || text.includes('OH&SMS')) return 'ohsms';
      if (text.includes('HACCP')) return 'haccp';
      if (text.includes('FSSC')) return 'fssc';
      if (text.includes('22000') || text.includes('FSMS') || text.includes('FOOD')) return 'fsms';
      if (text.includes('22301') || text.includes('BCMS')) return 'bcms';
      if (text.includes('27001') || text.includes('ISMS') || text.includes('27701') || text.includes('PIMS')) return 'isms';
      return '';
    }

    function applyAIMandayCalculation(mandayCalculation) {
      if (!mandayCalculation || !Array.isArray(mandayCalculation.standards)) return;

      const stdHeaders = Array.from(document.querySelectorAll('#summary_thead th')).slice(1, -1);
      if (!stdHeaders.length) return;

      mandayCalculation.standards.forEach(function (calc) {
        if (!calc || calc.base_mandays === null || calc.base_mandays === undefined) return;

        const ruleType = String(calc.rule_type || '').toLowerCase();
        const matchedHeader = stdHeaders.find(function (th) {
          const stdName = th.textContent.trim();
          const headerRuleType = getMandayRuleTypeForStandard(stdName);
          return headerRuleType && headerRuleType === ruleType;
        });

        if (!matchedHeader) return;

        const stdName = matchedHeader.textContent.trim();
        const md5Input = document.querySelector('[name="md5_' + stdName + '"]');
        if (md5Input) {
          md5Input.value = (parseFloat(calc.base_mandays) || 0).toFixed(2);
        }
      });

      if (mandayCalculation.warnings && mandayCalculation.warnings.length) {
        console.warn('AI manday calculation warnings:', mandayCalculation.warnings);
      }

      runSummaryCalculations();
    }

    // ----------------------------------------------------------------
    // SECTION 21: Initial vs Quoted Mandays
    // ----------------------------------------------------------------

    function calculateSection21(totalIAF, totalFinal) {
      const setEl = function (id, val) {
        const el = document.getElementById(id);
        if (el) el.value = val;
      };
      setEl('initial_md_total', totalIAF.toFixed(2) + ' md');
      setEl('initial_sa', (totalIAF / 3).toFixed(2) + ' md');
      setEl('initial_rea', (totalIAF * 2 / 3).toFixed(2) + ' md');
      setEl('quoted_pra', (totalFinal / 4).toFixed(2));
      setEl('quoted_ra', (totalFinal * 3 / 4).toFixed(2));
      setEl('quoted_sa', (totalFinal / 3).toFixed(2));
      setEl('quoted_rea', (totalFinal * 2 / 3).toFixed(2));
    }

    function applyAISection21Split(section21Split) {
      if (!section21Split) return;

      const initial = section21Split.initial_mandays_split || {};
      const quoted = section21Split.quoted_mandays_split || {};
      const valuesById = {
        initial_md_total: initial.initial_total || quoted.initial_total,
        initial_sa: initial.initial_sa || quoted.initial_sa,
        initial_rea: initial.initial_rea || quoted.initial_rea,
        quoted_pra: quoted.quoted_pra,
        quoted_ra: quoted.quoted_ra,
        quoted_sa: quoted.quoted_sa,
        quoted_rea: quoted.quoted_rea
      };

      Object.keys(valuesById).forEach(function (id) {
        const value = valuesById[id];
        const el = document.getElementById(id);
        if (el && value !== undefined && value !== null) el.value = value;
      });

      const totalFinal = section21Split.inputs && section21Split.inputs.total_final;
      if (totalFinal !== undefined && totalFinal !== null && totalFinal !== '') {
        calculateSection21new(Number(totalFinal));
      }
    }

    function setEl(name, value) {
        const el = document.querySelector(`[name="${name}"]`);

        if (el) {
            el.value = value;
        }
    }

    function roundMandays(value) {

      const integerPart = Math.floor(value);
      const decimalPart = value - integerPart;

      if (decimalPart <= 0.25) {
          return integerPart;
      }
      else if (decimalPart <= 0.75) {
          return integerPart + 0.5;
      }
      else {
          return integerPart + 1;
      }
  }

    function calculateSection21new(totalFinal) {

        setEl('ap_md_pra', roundMandays(totalFinal / 4).toFixed(2));

        setEl('ap_md_ra', roundMandays(totalFinal * 3 / 4).toFixed(2));

        setEl('ap_md_sa1', roundMandays(totalFinal / 3).toFixed(2));

        setEl('ap_md_sa2', roundMandays(totalFinal / 3).toFixed(2));

        setEl('ap_md_rea', roundMandays(totalFinal * 2 / 3).toFixed(2));
    }

    // ----------------------------------------------------------------
    // MDR AUDIT DAY CALCULATOR
    // ----------------------------------------------------------------

    function attachMDRCalculators() {
      document.querySelectorAll('.calc-input').forEach(function (input) {
        input.addEventListener('input', calculateAuditDays);
      });
    }

    function calculateAuditDays() {
      const desktop = Number(document.getElementById('sch_fourth_desktop')?.value || 0);
      const onsite = Number(document.getElementById('sch_fourth_onsite')?.value || 0);
      const fifth = Number(document.getElementById('sch_fifth')?.value || 0);
      const report = Number(document.getElementById('report_writing')?.value || 0);
      const totalFourth = desktop + onsite;
      const finalTotal = totalFourth + fifth + report;
      const t4El = document.getElementById('sch_fourth_total');
      const tEl = document.getElementById('total_md');
      if (t4El) t4El.value = totalFourth;
      if (tEl) tEl.value = finalTotal;
    }

    // ----------------------------------------------------------------
    // APPENDIX INITIALISATION (C & D)
    // ----------------------------------------------------------------

    function initAppendices() {
      // Past Performance (Appendix C)
      renderPastPerformanceRows(getCurrentStandardType());

      // Remote Justifications (Appendix D - table 1)
      const rjTbody = document.getElementById('remote_justification_tbody');
      if (rjTbody) {
        REMOTE_JUST_ROWS.forEach(function (row, i) {
          rjTbody.innerHTML +=
            '<tr><td>' + (i + 1) + '</td>' +
            '<td class="b012-fs-075">' + row + '</td>' +
            '<td><select class="form-control form-control-sm" name="rj_yn_' + i + '">' +
            '<option value="">-</option><option>Yes</option><option>No</option>' +
            '</select></td></tr>';
        });
      }

      // Remote Justifications (Appendix D - table 1)
      const crpanel = document.getElementById('recom_by_crpanel_tbody');
      if (crpanel) {
        RECOM_CR_PANEL.forEach(function (row, i) {
          crpanel.innerHTML +=
            '<tr><td>' + (i + 1) + '</td>' +
            '<td class="b012-fs-075">' + row + '</td>' +
            '<td><select class="form-control form-control-sm" name="cr_panel_yn_' + i + '">' +
            '<option value="">-</option><option>Yes</option><option>No</option>' +
            '</select></td></tr>';
        });
      }

      // Risk Ratings
      const rrTbody = document.getElementById('remote_risk_analysis_tbody');
      if (rrTbody) {
        [
          'Scope Complexity',
          'Risk Level of Remote Audit',
          'Poor quality of network/ communication',
          'Lack in Prior knowledge of client',
          'Travel ability to client site & logistic',
          'Control level over COVID 19 Pandemic in that area',
          'Final Average'
        ].forEach(function (f, i) {
          rrTbody.innerHTML +=
            '<tr><td class="b012-fs-07">' + f + '</td>' +
            '<td><input type="number" class="form-control form-control-sm" name="rr_rate_' + i + '" min="1" max="3" value=""></td></tr>';
        });
      }

      // Confidence Ratings
      const crTbody = document.getElementById('remote_confidence_analysis_tbody');
      if (crTbody) {
        [
          'Control level over COVID 19 Pandemic in that area',
          'Risk level of Remote Audit',
          'Inappropriateness of Previous Cycle Records',
          'Audit site free from any Regional Problem such as Flood, Storm etc.',
          'Final Average'
        ].forEach(function (f, i) {
          crTbody.innerHTML +=
            '<tr><td class="b012-fs-07">' + f + '</td>' +
            '<td><input type="number" class="form-control form-control-sm" name="cr_rate_' + i + '" min="1" max="3" value=""></td></tr>';
        });
      }
    }

    // ----------------------------------------------------------------
    // FORM SERIALISATION (getFormJson)
    // ----------------------------------------------------------------

    function parseJustificationTableData(tableId) {
      const table = document.getElementById(tableId);
      if (!table) return { justifications: [], total: {} };
      const data = { justifications: [], total: {} };
      const keys = Array.from(table.querySelectorAll('tbody input[data-col]'))
        .map(function (inp) { return inp.dataset.col; })
        .filter(function (key, index, arr) { return key && arr.indexOf(key) === index; });

      table.querySelectorAll('tbody tr').forEach(function (row) {
        const cells = row.querySelectorAll('td');
        if (cells.length < 3) return;
        const entry = {
          s_no: parseInt(cells[0].textContent.trim()),
          justification: cells[1].textContent.trim()
        };
        keys.forEach(function (key) {
          entry[key] = parseFloat(row.querySelector('[data-col="' + key + '"]')?.value) || 0;
        });
        data.justifications.push(entry);
      });

      const prefix = tableId.startsWith('reduction') ? 'reduction' : 'increase';
      keys.forEach(function (key) {
        data.total[key] = parseFloat(document.getElementById(prefix + '_total_' + key)?.textContent) || 0;
      });
      return data;
    }

    function getFormJson() {
      syncTeamRoleAvailability();
      syncCodeHolderControls();

      const form = document.getElementById('b012Form');
      const formData = new FormData(form);
      const json = {};

      const SKIP_PREFIXES = ['site_', 'food_site_', 'emp_conv_', 'food_conv_', 'food_ap_', 'ap_', 'reaffirm', 'changes_addition'];

      for (const [key, value] of formData.entries()) {
        if (SKIP_PREFIXES.some(function (p) { return key.startsWith(p); })) continue;
        if (key.endsWith('[]')) {
          const cleanKey = key.slice(0, -2);
          if (!json[cleanKey]) json[cleanKey] = [];
          json[cleanKey].push(value);
        } else {
          json[key] = (value === 'true') ? true : (value === 'false') ? false : value;
        }
      }

      const standardType = String(json['standard_type'] || '').toLowerCase();
      json['standard_type'] = standardType;
      const leaderSelect = document.getElementById('review_at_ho_by_name');
      json.review_at_ho_by_name = leaderSelect && leaderSelect.value ? leaderSelect.value : '';
      if (standardType === 'it_schemes' || standardType === 'it_isms' || standardType === 'it_pims') {
        json.review_at_ho_by_name = getVal('it_isms_review_at_ho_name') || json.review_at_ho_by_name;
        json.review_at_ho_date = getVal('it_isms_review_at_ho_date') || json.review_at_ho_date || '';
        json.reviewer_code_complexity = getVal('it_isms_reviewer_code_complexity') || json.reviewer_code_complexity || '';
        json.independent_verification_by_quality = getVal('it_isms_independent_verification_by_quality') || json.independent_verification_by_quality || '';
      }

      const memberCheckboxes = document.querySelectorAll('.team-member-chk:checked');
      json.team_members = Array.from(memberCheckboxes).map(cb => cb.value);
      json.code_holders = getSelectedCodeHolderNames();

      const expertSelect = document.querySelector('[name="technical_expert_with_code"]');
      json.technical_expert_with_code = expertSelect && expertSelect.value ? [expertSelect.value] : [];

      const auditorSelect = document.querySelector('[name="auditors_internal_external"]');
      json.auditors_internal_external = auditorSelect && auditorSelect.value ? [auditorSelect.value] : [];

      if (isFullReviewStandardType(standardType)) {
        // Personnel
        const personnelData = { personnel: [], total: {} };
        document.querySelectorAll('#effective_personnel_table tbody tr').forEach(function (row) {
          const cells = row.querySelectorAll('td');
          if (cells.length >= 1) {
            const actualInput = row.querySelector('input.personnel-actual') || row.querySelector('input');
            const convInput = row.querySelector('input.personnel-conv') || row.querySelectorAll('input')[1];
            personnelData.personnel.push({
              type: cells[0].textContent.trim(),
              actual: parseFloat(actualInput?.value || 0) || 0,
              conversion: parseFloat(convInput?.value || 0) || 0
            });
          }
        });
        personnelData.total = {
          actual: parseFloat(document.getElementById('total_actual_personnel')?.textContent) || 0,
          conversion: parseFloat(document.getElementById('total_conversion_personnel')?.textContent) || 0
        };
        json.effective_personnel = personnelData;

        // Justification tables
        json.reduction_justifications = parseJustificationTableData('reduction_justifications_table');
        json.increase_justifications = parseJustificationTableData('increase_justifications_table');

        // Manday summary
        const standards = Array.from(document.querySelectorAll('#summary_thead th')).slice(1, -1).map(function (th) { return th.textContent.trim(); });
        const summaryData = { rows: { md5: {}, increased: {}, decreased: {}, after: {} }, offsite_audit: getVal('offsite_audit_val'), synergy: getVal('synergy_val') };
        standards.forEach(function (std) {
          summaryData.rows.md5[std] = getVal('md5_' + std);
          summaryData.rows.increased[std] = getVal('inc_' + std);
          summaryData.rows.decreased[std] = getVal('dec_' + std);
          const afterCell = document.querySelector('.after-val[data-std="' + std + '"]');
          summaryData.rows.after[std] = afterCell ? afterCell.textContent : '0';
        });
        summaryData.final_total = document.getElementById('final_total_mandays')?.textContent || '0';
        if (isFoodSchemeType(standardType)) {
          summaryData.food_notes = getFoodMandayNotesData();
          json.justification_and_calculation_notes = summaryData.food_notes.additional_notes || '';
        }
        json.manday_summary = summaryData;

        // Section 21
        json.quoted_mandays_split = {
          initial_total: document.getElementById('initial_md_total')?.value || '',
          initial_sa: document.getElementById('initial_sa')?.value || '',
          initial_rea: document.getElementById('initial_rea')?.value || '',
          quoted_pra: getVal('quoted_pra'),
          quoted_ra: getVal('quoted_ra'),
          quoted_sa: getVal('quoted_sa'),
          quoted_rea: getVal('quoted_rea')
        };

        json.initial_mandays_split = {
          initial_total: document.getElementById('initial_md_total')?.value || '',
          initial_sa: document.getElementById('initial_sa')?.value || '',
          initial_rea: document.getElementById('initial_rea')?.value || ''
        };

        // --- Updated Multi-site Serialization ---
const locations = getAppendixALocationLabels(standardType);
const temporarySiteSummary = getAppendixASummaryValues(0);
const multisiteSummary = getAppendixASummaryValues(1);
json.multi_site_organisation_info = {
    total_temp_sites: temporarySiteSummary.total,
    sampling: temporarySiteSummary.sampling,
    total_locations: multisiteSummary.total,
    location_sampling: multisiteSummary.sampling,
    company_name: getVal('multi_site_company_name'),
    details: locations.map(function (loc, i) {
        return {
            location: loc,
            address: getAppendixASiteFieldValue('site_addr', i, standardType),
            employees: getAppendixASiteFieldValue('site_emp', i, standardType),
            employees_conversion: getAppendixASiteFieldValue('site_emp_conversion', i, standardType),
            shifts: getAppendixASiteFieldValue('site_shifts', i, standardType),
            nace_scope: getAppendixASiteFieldValue('site_nace', i, standardType),
            complexity: getAppendixASiteFieldValue('site_comp', i, standardType),
            team: {
                assessor: getAppendixASiteFieldValue('site_assessor', i, standardType),
                tech_expert: getAppendixASiteFieldValue('site_tech', i, standardType)
            },
            mandays: { 
                pra: getAppendixASiteFieldValue('site_pra', i, standardType),
                ra: getAppendixASiteFieldValue('site_ra', i, standardType),
                sa: getAppendixASiteFieldValue('site_sa', i, standardType),
                rea: getAppendixASiteFieldValue('site_rea', i, standardType)
            }
        };
    }),
    conversion_table: isFoodSchemeType(standardType) ? [] : locations.map(function (loc, i) {
        const entry = { location: loc };
        ['office', 'ind', 'des', 'drv', 'unsk', 'temp', 'part', 'total'].forEach(function (pt) {
            entry[pt] = { 
                actual: getVal('emp_conv_' + pt + '_act_' + i), 
                conversion: getVal('emp_conv_' + pt + '_con_' + i) 
            };
        });
        return entry;
    }),
    food_appendix_a: getFoodAppendixAData(),
    food_conversion_table: isFoodSchemeType(standardType) ? getFoodAppendixConversionData() : null
};

        // Audit Programme (Appendix B)
        const programmeData = {
          header: {
            org_name: isMDRStandardType(standardType) ? (getVal('mdr_ap_org_name') || getVal('ap_org_name')) : getVal('ap_org_name'),
            man_days: {
              pra: isMDRStandardType(standardType) ? getVal('mdr_ap_md_tra') : getVal('ap_md_pra'),
              ra: isMDRStandardType(standardType) ? getVal('mdr_ap_md_oa') : getVal('ap_md_ra'),
              sa1: getVal('ap_md_sa1'),
              sa2: getVal('ap_md_sa2'),
              rea: getVal('ap_md_rea')
            },
            mm_yyyy: {
              pra: isMDRStandardType(standardType) ? getVal('mdr_ap_my_tra') : getVal('ap_my_pra'),
              ra: isMDRStandardType(standardType) ? getVal('mdr_ap_my_oa') : getVal('ap_my_ra'),
              sa1: getVal('ap_my_sa1'),
              sa2: getVal('ap_my_sa2'),
              rea: getVal('ap_my_rea')
            },
            mdr_schedule: isMDRStandardType(standardType) ? {
              forth_schedule_tra: { man_days: getVal('mdr_ap_md_tra'), mm_yyyy: getVal('mdr_ap_my_tra') },
              fifth_schedule_oa: { man_days: getVal('mdr_ap_md_oa'), mm_yyyy: getVal('mdr_ap_my_oa') }
            } : null,
            cycle_no: getVal('cycle_no'),
            arn: {
                pra: addCycleToArn(getVal('ap_arn_pra')),
                ra: addCycleToArn(getVal('ap_arn_ra')),
                sa1: addCycleToArn(getVal('ap_arn_sa1')),
                sa2: addCycleToArn(getVal('ap_arn_sa2')),
                rea: addCycleToArn(getVal('ap_arn_rea'))
            }
          },
          checklist: [],
          inputs: {
            reaffirm_details: ['r_pra', 'r_ra', 'r_sa1', 'r_sa2', 'r_rea'].map(function (n) { return getVal(n); }).join('\n---\n'),
            changes_addition_details: getVal('changes_addition_details'),
            compliance_review_date: getVal('compliance_review_date'),
            compliance_comments: getVal('compliance_comments'),
            certification_decision: getVal('certification_decision')
          }
        };

        // Capture checklist rows from Appendix-B checkbox table.
        // Old selectors used #audit_programme_tbody and data-col attrs that are not present in HTML.
        const appendixBContainer = document.getElementById('appendix_b_container');
        const checklistTable = isFoodSchemeType(standardType)
          ? document.getElementById('food_appendix_b_table')
          : document.getElementById('qeo_appendix_b_checklist_table');
        const appendixBFieldValues = {};

        if (appendixBContainer) {
          appendixBContainer.querySelectorAll('input[name], textarea[name], select[name]').forEach(function (field) {
            if (!field.name) return;
            if (isFieldHidden(field, appendixBContainer)) return;
            if (field.type === 'checkbox') {
              appendixBFieldValues[field.name] = !!field.checked;
            } else {
              appendixBFieldValues[field.name] = field.value;
            }
          });
        }

        if (checklistTable) {
          checklistTable.querySelectorAll('tbody tr').forEach(function (row) {
            const cells = row.querySelectorAll('td');
            if (!cells.length) return;

            const label = (row.querySelector('[data-checklist-label]')?.textContent || cells[0]?.textContent || '').trim();
            const checkboxes = row.querySelectorAll('input[type="checkbox"]');

            // Skip rows that are not checklist rows
            if (!label || checkboxes.length < 2) return;

            const item = {
              label: label,
              stage1: !!checkboxes[0]?.checked,
              stage2: !!checkboxes[1]?.checked,
              sa1: !!checkboxes[2]?.checked,
              sa2: !!checkboxes[3]?.checked,
              rea: !!checkboxes[4]?.checked
            };
            if (isMDRStandardType(standardType)) {
              item.forth_schedule_tra = !!checkboxes[0]?.checked;
              item.fifth_schedule_oa = !!checkboxes[1]?.checked;
            }
            programmeData.checklist.push(item);
          });
        }
        programmeData.inputs.field_values = appendixBFieldValues;
        json.audit_programme = programmeData;

        // Appendices C & D
        json.past_performance_review = getPastPerformanceRows(standardType).map(function (label, i) {
          return { label: label, remark: getVal('pp_remark_' + i) };
        });

        json.remote_audit_analysis = {
          justifications: REMOTE_JUST_ROWS.map(function (label, i) {
            return { label: label, yn: getVal('rj_yn_' + i) };
          }),
          cr_panel_rows: RECOM_CR_PANEL.map(function (label, i) {
            return { label: label, yn: getVal('cr_panel_yn_' + i) };
          }),
          other_reason: getVal('remote_other_reason'),
          risk_ratings: Array.from(document.querySelectorAll('#remote_risk_analysis_tbody input')).map(function (inp) {
            return { factor: inp.closest('tr').cells[0].textContent, rating: inp.value };
          }),
          confidence_ratings: Array.from(document.querySelectorAll('#remote_confidence_analysis_tbody input')).map(function (inp) {
            return { factor: inp.closest('tr').cells[0].textContent, rating: inp.value };
          }),
          metadata: {
            ict: getVal('remote_ict'),
            infra_permits: getVal('remote_infra'),
            bscic_capable: getVal('remote_capability'),
            translator: getVal('remote_translator')
          },
          manday_quotes: {
            pra: { a: getVal('rem_pra_a'), b: getVal('rem_pra_b'), team: getVal('rem_pra_team'), team_b: getVal('rem_pra_b_team') },
            ra: { a: getVal('rem_ra_a'), b: getVal('rem_ra_b'), team: getVal('rem_ra_team'), team_b: getVal('rem_ra_b_team') },
            sa: { a: getVal('rem_sa_a'), b: getVal('rem_sa_b'), team: getVal('rem_sa_team'), team_b: getVal('rem_sa_b_team') },
            rea: { a: getVal('rem_rea_a'), b: getVal('rem_rea_b'), team: getVal('rem_rea_team'), team_b: getVal('rem_rea_b_team') }
          }
        };

      } else if (standardType === 'mdr') {
        // MDR data — extend here if getMdrTableJson is later implemented
        json.mdr_data = typeof getMdrTableJson === 'function' ? getMdrTableJson() : {};
      } else if (standardType === 'it_schemes' || standardType === 'it' || standardType === 'it_isms' || standardType === 'it_pims') {
        getITFormData(json);
      }

      return json;
    }

    // ----------------------------------------------------------------
    // FORM SAVE HANDLER
    // ----------------------------------------------------------------

async function handleFormSave() {
    const fullPayload = getFormJson();
    const urlParams = new URLSearchParams(window.location.search);
    const existingId = urlParams.get('id') || '';   // ← already in your code, just confirm this line exists

    const payload = {
        b012_id: existingId,   // empty string on new, ID string on edit
        lead_id: fullPayload.lead_id,
        temp_number: fullPayload.temporary_number || '',
        std_type: fullPayload.standard_type,
        enteredBy: fullPayload.enteredBy,
        form_data: fullPayload
    };
      const fd = new FormData();
      fd.append('payload', JSON.stringify(payload));
      ['mdr_ec_certificate_1', 'mdr_ec_certificate_2'].forEach(function (fieldName) {
        const input = document.querySelector('input[type="file"][name="' + fieldName + '"]');
        const file = input && input.files && input.files[0];
        if (file) fd.append(fieldName, file);
      });

      try {
        const response = await fetch(BASE_URL + 'addB012_save/', {
          method: 'POST',
          headers: { 'X-CSRFToken': getCSRFToken() },
          body: fd
        });

        const result = await response.json();

        if (result.success) {
          Swal.fire({
            title: 'Success',
            text: 'B012 form saved successfully!',
            icon: 'success',
            customClass: {
              popup: 'b012-analysis-complete-popup'
            },
            didOpen: (popup) => {
              popup.querySelector('.swal2-checkbox')?.remove();
            }
          });
          setTimeout(function () { window.location.href = BASE_URL + 'addB012/?id=' + result.b012_id; }, 1200);
        } else {
          Swal.fire('Error', 'Failed to save form: ' + (result.message || 'Unknown error'), 'error');
        }
      } catch (e) {
        console.error('Save error:', e);
        Swal.fire('Request Error', 'An error occurred while submitting the form.', 'error');
      }
    }

    // ----------------------------------------------------------------
    // AI LOADING MODAL
    // ----------------------------------------------------------------

    const AI_REASONING_LOG = [
      'Loading lead document context...',
      'Parsing B001 questionnaire responses...',
      'Identifying applicable standard type...',
      'Extracting company scope and location data...',
      'Reading employee and shift parameters...',
      'Cross-referencing IAF / NACE codes...',
      'Evaluating statutory & regulatory requirements...',
      'Assessing non-applicable clause exclusions...',
      'Computing audit man-day estimates...',
      'Applying risk level classification logic...',
      'Reviewing outsourced process declarations...',
      'Validating accreditation standard mapping...',
      'Generating contract review recommendations...',
      'Checking MDR 2017 Schedule V alignment...',
      'Finalizing B012 pre-contract output...'
    ];

    let _aiLogTimer = null;
    let _aiProgressTimer = null;
    let _aiLogIndex = 0;
    let _aiProgress = 0;

    function _getTimestamp() {
      const now = new Date();
      return (
        String(now.getHours()).padStart(2, '0') + ':' +
        String(now.getMinutes()).padStart(2, '0') + ':' +
        String(now.getSeconds()).padStart(2, '0')
      );
    }

    function openAILoadingModal() {
      const overlay = document.getElementById('ai-loading-overlay');
      const logInner = document.getElementById('ai-log-inner');
      const fillEl = document.getElementById('ai-progress-fill');
      const statusEl = document.getElementById('ai-status-text');

      overlay.classList.add('active');
      logInner.innerHTML = '';
      _aiLogIndex = 0;
      _aiProgress = 0;
      fillEl.style.width = '0%';

      _aiLogTimer = setInterval(function () {
        if (_aiLogIndex >= AI_REASONING_LOG.length) return;
        const prev = logInner.querySelector('.ai-log-line.active');
        if (prev) {
          prev.classList.replace('active', 'done');
          const tick = prev.querySelector('.ai-log-tick');
          if (tick) { tick.textContent = '✓'; tick.classList.remove('pending'); }
        }
        const line = document.createElement('div');
        line.className = 'ai-log-line active';
        line.innerHTML =
          '<span class="ai-log-time">' + _getTimestamp() + '</span>' +
          '<span class="ai-log-tick pending">◌</span>' +
          '<span>' + AI_REASONING_LOG[_aiLogIndex] + '</span>';
        logInner.appendChild(line);
        logInner.scrollTop = logInner.scrollHeight;
        statusEl.textContent = AI_REASONING_LOG[_aiLogIndex];
        _aiLogIndex++;
      }, 750);

      _aiProgressTimer = setInterval(function () {
        const target = Math.min((_aiLogIndex / AI_REASONING_LOG.length) * 92, 92);
        if (_aiProgress < target) {
          _aiProgress += (target - _aiProgress) * 0.12 + 0.3;
          fillEl.style.width = _aiProgress.toFixed(1) + '%';
        }
      }, 200);
    }

    function closeAILoadingModal() {
      clearInterval(_aiLogTimer);
      clearInterval(_aiProgressTimer);

      const fillEl = document.getElementById('ai-progress-fill');
      const statusEl = document.getElementById('ai-status-text');
      const logInner = document.getElementById('ai-log-inner');
      const active = logInner.querySelector('.ai-log-line.active');

      if (active) {
        active.classList.replace('active', 'done');
        const tick = active.querySelector('.ai-log-tick');
        if (tick) { tick.textContent = '✓'; tick.classList.remove('pending'); }
      }

      fillEl.style.transition = 'width 0.5s ease';
      fillEl.style.width = '100%';
      statusEl.textContent = 'Analysis complete.';

      setTimeout(function () {
        document.getElementById('ai-loading-overlay').classList.remove('active');
        fillEl.style.transition = '';
        fillEl.style.width = '0%';
      }, 650);
    }

    // ----------------------------------------------------------------
    // AI ANALYSIS TRIGGER
    // ----------------------------------------------------------------

    window.triggerAIAnalysis = async function () {
      const leadId = document.getElementById('lead_id').value;
      const stdType = document.getElementById('standard_type').value;
      const btn = document.getElementById('btn-ai-analyze');

      if (!leadId || !stdType) {
        Swal.fire('Selection Required', 'Please select a Lead and Standard Type first.', 'warning');
        return;
      }

      if (String(stdType).toLowerCase() !== 'iso') {
        Swal.fire('Coming Soon', 'AI analysis is coming soon for this standard type.', 'info');
        return;
      }

      openAILoadingModal();
      btn.disabled = true;

      try {
        const url = '/ai/analyze-b12/?lead_id=' + encodeURIComponent(leadId) + '&std_type=' + encodeURIComponent(stdType);
        const response = await fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest' } });
        const contentType = response.headers.get('content-type') || '';
        const result = contentType.includes('application/json')
          ? await response.json()
          : { success: false, message: await response.text() };

        if (!response.ok || !result.success) {
          throw new Error(result.message || 'AI analysis request failed.');
        }

        const ai = result.data;

        if (ai.module_1_16) {
          const m1 = ai.module_1_16;
          setValue('approximate_pra_date', m1.approximate_pra_date);
          setValue('ra_date', m1.ra_date);
          setValue('company_profile_quest_filled', m1.company_profile_quest_filled);
          setValue('geo_location_within_accreditation', m1.geo_location_within_accreditation);
          setValue('any_change_in_proposal', m1.any_change_in_proposal);
          setValue('application_form_b002_filled', m1.application_form_b002_filled);
          setValue('iaf_code_technical_area', m1.iaf_code_technical_area);
          setValue('nace_02_code', m1.a38_code || m1.nace_02_code);
          setValue('process_complexity', m1.process_complexity);
          setValue('shift_exclusion_justification', m1.shift_exclusion_justification);
          // setValue('accreditation_available', m1.accreditation_available);
          setValue('accepted_declined_status', m1.accepted_declined_status);
          setValue('prior_audit_results', m1.prior_audit_results);

          const selectedLead = getSelectedLead();
          if (selectedLead) renderMandaySummary(selectedLead);
          applyAIMandayCalculation(ai.manday_calculation);
          applyAISection21Split(ai.section21_manday_split);
          applyAuditProgrammeScheduleDefaults();
          updateReviewerTechnicalString();
        }

        Swal.fire({
          title: 'Analysis Complete',
          text: 'Relevant sections have been updated.',
          icon: 'success',
          customClass: {
            popup: 'b012-analysis-complete-popup'
          },
          didOpen: (popup) => {
            popup.querySelector('.swal2-checkbox')?.remove();
          }
        });

      } catch (err) {
        console.error('AI Error:', err);
        Swal.fire('Error', 'Failed to process AI analysis: ' + err.message, 'error');
      } finally {
        closeAILoadingModal();
        btn.disabled = false;
      }
    };

function applyPrefillFromB012(prefillData) {
    if (!prefillData) return;
    window.B012_MDR_EC_CERTIFICATES = prefillData.mdr_ec_certificates || {};
    renderMDRAppendixCSavedUploads(window.B012_MDR_EC_CERTIFICATES);

    const boolToStr = (val) => {
        if (val === true || val === "True" || val === "true") return "true";
        if (val === false || val === "False" || val === "false") return "false";
        return val !== null && val !== undefined ? String(val) : "";
    };

    // 1. Simple text/select/textarea inputs
    const flatFields = [
        'company_name', 'client_permanent_no', 'management_standard', 'location',
        'approximate_pra_date', 'ra_date',
        'scope', 'additional_scope_info', 'scheme_reference',

        // 3
        'if_change_review_remarks', 

        // 5-13
        'iaf_code_technical_area', 'nace_02_code', 'process_complexity', 'outsourced_process', 'shifts_code',
        'statutory_requirements', 'non_applicable_requirements', 'shift_exclusion_justification', 'accreditation_available',

        // 15-16
        'reason_for_declining', 'prior_audit_results', 
        
        'communication_mode',

        // 20. Client Documents Integration
        'ref_b001_questionaire_rating', 'auditor_integration_ref_iaf_md11',
        'total_synergy_ref_iaf_md11', 'cycle_no',
        
        // 22-23. Review and Verification
        'review_at_ho_date',
        'reviewer_code_complexity', 'independent_verification_by_quality',

        'justification_and_calculation_notes', 'certification_decision', 'remote_other_reason',
        'compliance_review_date', 'compliance_comments',
        'lead_name', 'standard', 'acknowledge',
    ];

    flatFields.forEach(key => {
        const el = document.querySelector(`[name="${key}"]`) || document.getElementById(key);
        if (el && prefillData[key] !== undefined && prefillData[key] !== null && prefillData[key] !== "None") {
            el.value = key === 'cycle_no' && String(prefillData[key]).trim() === ''
                ? '0'
                : String(prefillData[key]);
        }
    });

    if (isITStandardType(prefillData.standard_type || document.getElementById('standard_type')?.value)) {
        applyITPrefill(prefillData);
    }
    applyMDRStandardRegulationValue(isMDRStandardType(prefillData.standard_type || document.getElementById('standard_type')?.value));

    // 2. Boolean selects
    [
      // 1
      'company_profile_quest_filled', 
      // 2
      'geo_location_within_accreditation',
      // 4
      'application_form_b002_filled', 
      // 15
      'reason_communicated_to_client'
    ].forEach(key => {
        const el = document.querySelector(`[name="${key}"]`);
        if (el) el.value = boolToStr(prefillData[key]);
    });

    // 3. Non-bool selects
    [
      // 3 
      'any_change_in_proposal', 
      // 15
      'accepted_declined_status'
    ].forEach(key => {
        const el = document.querySelector(`[name="${key}"]`);
        if (el && prefillData[key]) el.value = prefillData[key];
    });

 

    // 4. Restore Team Leader select
    const leaderSelect = document.getElementById('review_at_ho_by_name');
    let leaderValue = prefillData.review_at_ho_by_name || '';
    if (typeof leaderValue === 'string' && leaderSelect) {
        const target = leaderValue.trim();
        leaderSelect.value = target;
        if (leaderSelect.value !== target) {
            const opt = Array.from(leaderSelect.options).find(o => String(o.value || '').trim() === target);
            if (opt) leaderSelect.value = opt.value;
        }
    }

    // 5. Restore Observers select
    let auditorsList = prefillData.observer || prefillData.auditors_internal_external || [];
    if (typeof auditorsList === 'string') {
        try { auditorsList = JSON.parse(auditorsList); } 
        catch(e) { 
            auditorsList = auditorsList.split(',').map(s => s.trim()).filter(Boolean);
        }
    }
    if (Array.isArray(auditorsList)) {
      auditorsList = auditorsList.map(s => String(s).trim()).filter(Boolean);
    }
    const auditorSelect = document.querySelector('[name="auditors_internal_external"]');
    if (auditorSelect) {
        const target = Array.isArray(auditorsList) ? String(auditorsList[0] || '').trim() : String(auditorsList || '').trim();
        auditorSelect.value = target;
        if (auditorSelect.value !== target) {
            const opt = Array.from(auditorSelect.options).find(o => String(o.value || '').trim() === target);
            if (opt) auditorSelect.value = opt.value;
        }
    }

    // 6. Restore Technical Expert select
    let expertsList = prefillData.technical_expert || prefillData.technical_expert_with_code || [];
    if (typeof expertsList === 'string') {
        try { expertsList = JSON.parse(expertsList); }
        catch(e) {
            expertsList = expertsList.split(',').map(s => s.trim()).filter(Boolean);
        }
    }
    if (Array.isArray(expertsList)) {
      expertsList = expertsList.map(s => String(s).trim()).filter(Boolean);
    }
    const expertSelect = document.querySelector('[name="technical_expert_with_code"]');
    if (expertSelect) {
        const target = Array.isArray(expertsList) ? String(expertsList[0] || '').trim() : String(expertsList || '').trim();
        expertSelect.value = target;
        if (expertSelect.value !== target) {
            const opt = Array.from(expertSelect.options).find(o => String(o.value || '').trim() === target);
            if (opt) expertSelect.value = opt.value;
        }
    }

    // 7. Restore Team Members checkboxes
    let teamMembersList = prefillData.team_members || prefillData.independent_verification_by_quality || [];
    if (typeof teamMembersList === 'string') {
        try { teamMembersList = JSON.parse(teamMembersList); }
        catch(e) {
            teamMembersList = teamMembersList.split(',').map(s => s.trim()).filter(Boolean);
        }
    }
    if (Array.isArray(teamMembersList)) {
      teamMembersList = teamMembersList.map(s => String(s).trim()).filter(Boolean);
    }
    document.querySelectorAll('.team-member-chk').forEach(cb => {
        const cbVal = String(cb.value || '').trim();
        cb.checked = Array.isArray(teamMembersList)
            ? teamMembersList.map(v => String(v || '').trim()).includes(cbVal)
            : cbVal === String(teamMembersList || '').trim();
    });

    restoreCodeHolderSelections(prefillData.code_holders || []);
    refreshSelectionDisplay();

    // 6. Restore Personnel Table (Section 17)
    const personnelData = prefillData.effective_personnel;
    if (personnelData && Array.isArray(personnelData.personnel)) {
        // Wait for DOM — personnel table is built by populatePersonnelTable
        const tryRestorePersonnel = (attemptsLeft) => {
            const rows = document.querySelectorAll('#effective_personnel_table tbody tr');
            if (!rows.length && attemptsLeft > 0) {
                setTimeout(() => tryRestorePersonnel(attemptsLeft - 1), 100);
                return;
            }
            personnelData.personnel.forEach((pData, i) => {
                if (rows[i]) {
                    const actualInp = rows[i].querySelector('.personnel-actual');
                    const convInp = rows[i].querySelector('.personnel-conv');
                    if (actualInp) actualInp.value = pData.actual || 0;
                    if (convInp) convInp.value = pData.conversion || 0;
                }
            });
            calculatePersonnelTotals(false);
        };
        tryRestorePersonnel(10);
    }

    // 7. Restore Reduction Justification Table (Section 18-19)
    const fillJustifyTable = (data, tableId) => {
        if (!data) return;
        // data can be {justifications: [...]} or just an array
        const justifications = Array.isArray(data) ? data : (data.justifications || []);
        if (!justifications.length) return;

        const rows = document.querySelectorAll(`#${tableId} tbody tr`);
        justifications.forEach((rowData, i) => {
            if (!rows[i]) return;
            ['qms', 'ems', 'ohsms', 'enms', 'fsms', 'haccp', 'fssc'].forEach(col => {
                const inp = rows[i].querySelector(`[data-col="${col}"]`);
                if (inp) inp.value = rowData[col] !== undefined ? rowData[col] : 0;
            });
        });
        calculateTableTotals(tableId);
    };
    fillJustifyTable(prefillData.reduction_justifications, 'reduction_justifications_table');
    fillJustifyTable(prefillData.increase_justifications, 'increase_justifications_table');

    // 8. Restore Manday Summary — must wait for renderMandaySummary to build DOM
    if (prefillData.manday_summary) {
        const restoreMandaySummary = (attemptsLeft) => {
            const summaryThead = document.getElementById('summary_thead');
            if ((!summaryThead || !summaryThead.querySelector('th')) && attemptsLeft > 0) {
                setTimeout(() => restoreMandaySummary(attemptsLeft - 1), 150);
                return;
            }
            const rows = prefillData.manday_summary.rows || {};
            Object.keys(rows.md5 || {}).forEach(std => {
                const md5Inp = document.querySelector(`[name="md5_${std}"]`);
                if (md5Inp) md5Inp.value = rows.md5[std];
            });
            if (prefillData.manday_summary.offsite_audit !== undefined) {
                const offsiteInp = document.querySelector('[name="offsite_audit_val"]');
                if (offsiteInp) offsiteInp.value = prefillData.manday_summary.offsite_audit;
            }
            if (prefillData.manday_summary.synergy !== undefined) {
                const synergyInp = document.querySelector('[name="synergy_val"]');
                if (synergyInp) synergyInp.value = prefillData.manday_summary.synergy;
            }
            if (prefillData.manday_summary.food_notes) {
                applyFoodMandayNotesData(prefillData.manday_summary.food_notes);
            } else if (prefillData.justification_and_calculation_notes) {
                applyFoodMandayNotesData({ additional_notes: prefillData.justification_and_calculation_notes });
            }
            runSummaryCalculations();
        };
        restoreMandaySummary(10);
    }

    // 9. Restore Quoted Mandays (Section 21)
    if (prefillData.quoted_mandays_split) {
        const qm = prefillData.quoted_mandays_split;
        ['quoted_pra', 'quoted_ra', 'quoted_sa', 'quoted_rea'].forEach(key => {
            const el = document.getElementById(key);
            if (el && qm[key] !== undefined) el.value = qm[key];
        });
    }

    // 10. Restore Multi-site (Appendix A)
    if (prefillData.multi_site_organisation_info) {
        const ms = prefillData.multi_site_organisation_info;
        const appendixStdType = document.getElementById('standard_type')?.value || prefillData.standard_type || '';
        // console.log('Restoring Multi-site data:', ms);
        const setVal = (name, val) => {
            const el = document.querySelector(`[name="${name}"]`);
            if (el && val !== undefined && val !== null) el.value = val;
        };
        setAppendixASummaryValues(0, ms.total_temp_sites, ms.sampling);
        setAppendixASummaryValues(1, ms.total_locations, ms.location_sampling);
        setVal('multi_site_company_name', ms.company_name);
        applyFoodAppendixAData(ms.food_appendix_a);
        applyFoodAppendixConversionData(ms.food_conversion_table);
        (ms.details || []).forEach((site, i) => {
            setAppendixASiteFieldValue('site_addr', i, site.address, appendixStdType);
            setAppendixASiteFieldValue('site_emp', i, site.employees, appendixStdType);
            setAppendixASiteFieldValue('site_emp_conversion', i, site.employees_conversion, appendixStdType);
            setAppendixASiteFieldValue('site_shifts', i, site.shifts, appendixStdType);
            setAppendixASiteFieldValue('site_nace', i, site.nace_scope, appendixStdType);
            setAppendixASiteFieldValue('site_comp', i, site.complexity, appendixStdType);
            if (site.team) {
                setAppendixASiteFieldValue('site_assessor', i, site.team.assessor, appendixStdType);
                setAppendixASiteFieldValue('site_tech', i, site.team.tech_expert, appendixStdType);
            }
            if (site.mandays) {
                setAppendixASiteFieldValue('site_pra', i, site.mandays.pra, appendixStdType);
                setAppendixASiteFieldValue('site_ra', i, site.mandays.ra, appendixStdType);
                setAppendixASiteFieldValue('site_sa', i, site.mandays.sa, appendixStdType);
                setAppendixASiteFieldValue('site_rea', i, site.mandays.rea, appendixStdType);
            }
        });
    }

    // 10b. Restore Audit Programme header (Appendix B top table)
    if (prefillData.audit_programme && prefillData.audit_programme.header) {
        const h = prefillData.audit_programme.header;
        const md = h.man_days || {};
        const my = h.mm_yyyy || {};
        const ar = h.arn || {};
        if (h.cycle_no !== undefined && h.cycle_no !== null) {
            const cycleEl = document.getElementById('cycle_no');
            if (cycleEl) cycleEl.value = String(h.cycle_no).trim() === '' ? '0' : String(h.cycle_no);
        }
        const setN = (n, v) => {
            const el = document.querySelector('[name="' + n + '"]');
            if (el && v !== undefined && v !== null) el.value = v;
        };
        setN('ap_org_name', h.org_name);
        setN('ap_md_pra', md.pra); setN('ap_md_ra', md.ra); setN('ap_md_sa1', md.sa1); setN('ap_md_sa2', md.sa2); setN('ap_md_rea', md.rea);
        setN('ap_my_pra', my.pra); setN('ap_my_ra', my.ra); setN('ap_my_sa1', my.sa1); setN('ap_my_sa2', my.sa2); setN('ap_my_rea', my.rea);
        setN('ap_arn_pra', ar.pra); setN('ap_arn_ra', ar.ra); setN('ap_arn_sa1', ar.sa1); setN('ap_arn_sa2', ar.sa2); setN('ap_arn_rea', ar.rea);
        applyCycleToArnFields();
    }

      if (prefillData.audit_programme && prefillData.audit_programme.inputs && prefillData.audit_programme.inputs.field_values) {
        const appendixBFields = prefillData.audit_programme.inputs.field_values;
        Object.keys(appendixBFields).forEach(function (name) {
          const fields = Array.from(document.querySelectorAll('[name="' + name + '"]'));
          const el = fields.find(function (field) { return !isFieldHidden(field, document.getElementById('appendix_b_container')); }) || fields[0];
          if (!el) return;
          if (el.type === 'checkbox') {
            el.checked = !!appendixBFields[name];
          } else {
            el.value = appendixBFields[name];
          }
        });
        initialiseAppendixBTickCells(document.getElementById('appendix_b_container') || document);
      }

    // 11. Restore Audit Programme checkboxes (Appendix B) — match saved row labels to DOM rows
    if (prefillData.audit_programme && Array.isArray(prefillData.audit_programme.checklist)) {
        const checklist = prefillData.audit_programme.checklist;
        const norm = (s) => (s || '').replace(/\s+/g, ' ').trim().slice(0, 120);
        document.querySelectorAll('#iso_fields table tbody tr').forEach(function (row) {
            const checks = row.querySelectorAll('input[type="checkbox"]');
            if (checks.length !== 5) return;
            const label = norm(row.querySelector('[data-checklist-label]')?.textContent || row.cells[0]?.textContent || '');
            if (!label) return;
            const hit = checklist.find(function (c) {
                const cl = norm(c.label || '');
                return cl && (cl === label || label.indexOf(cl) === 0 || cl.indexOf(label) === 0);
            });
            if (!hit) return;
            checks[0].checked = !!hit.stage1;
            checks[1].checked = !!hit.stage2;
            checks[2].checked = !!hit.sa1;
            checks[3].checked = !!hit.sa2;
            checks[4].checked = !!hit.rea;
        });
        const ins = prefillData.audit_programme.inputs || {};
        const splitReaffirm = (s) => (typeof s === 'string' ? s.split('\n---\n') : []);
        const rf = splitReaffirm(ins.reaffirm_details);
        ['r_pra', 'r_ra', 'r_sa1', 'r_sa2', 'r_rea'].forEach(function (name, i) {
            const el = document.querySelector('[name="' + name + '"]');
            if (el && rf[i] !== undefined) el.value = rf[i] || '';
        });
        if (ins.changes_addition_details) {
            const chg = document.querySelector('[name="changes_addition_details"]');
            if (chg) chg.value = ins.changes_addition_details;
        }
    }

    // 12. Restore Past Performance (Appendix C)
    // Structure: [{label: "...", remark: "..."}, ...]
    if (Array.isArray(prefillData.past_performance_review)) {
        prefillData.past_performance_review.forEach((item, i) => {
            const el = document.querySelector(`[name="pp_remark_${i}"]`);
           if (el) {
            // Check if item is object {label, remark} or just string remark
            el.value = (typeof item === 'object') ? (item.remark || '') : item;
        }
        });
    } else if (prefillData.past_performance_review && prefillData.past_performance_review.remarks) {
        // Handle old format {rows: [...], remarks: [...]}
        prefillData.past_performance_review.remarks.forEach((remark, i) => {
            const el = document.querySelector(`[name="pp_remark_${i}"]`);
            if (el) el.value = remark || '';
        });
    }

    // 13. Restore Remote Audit (Appendix D)
    if (prefillData.remote_audit_analysis) {
        const ra = prefillData.remote_audit_analysis;
        const setVal = (name, val) => {
            const el = document.querySelector(`[name="${name}"]`);
            if (el && val !== undefined && val !== null) el.value = val;
        };
        (ra.justifications || []).forEach((item, i) => {
            setVal(`rj_yn_${i}`, item.yn);
        });
        if (ra.metadata) {
            setVal('remote_ict', ra.metadata.ict);
            setVal('remote_infra', ra.metadata.infra_permits);
            setVal('remote_capability', ra.metadata.bscic_capable);
            setVal('remote_translator', ra.metadata.translator);
        }
        if (ra.manday_quotes) {
            ['pra', 'ra', 'sa', 'rea'].forEach(stage => {
                const q = ra.manday_quotes[stage] || {};
                setVal(`rem_${stage}_a`, q.a);
                setVal(`rem_${stage}_b`, q.b);
                setVal(`rem_${stage}_team`, q.team);
                setVal(`rem_${stage}_b_team`, q.team_b);
            });
        }
        (ra.cr_panel_rows || []).forEach(function (item, i) {
            setVal('cr_panel_yn_' + i, item.yn);
        });
        (ra.risk_ratings || []).forEach(function (item, i) {
            const inp = document.querySelector('[name="rr_rate_' + i + '"]');
            if (inp) inp.value = item.rating != null ? item.rating : '';
        });
        (ra.confidence_ratings || []).forEach(function (item, i) {
            const inp = document.querySelector('[name="cr_rate_' + i + '"]');
            if (inp) inp.value = item.rating != null ? item.rating : '';
        });
        if (ra.other_reason) {
            const ta = document.querySelector('[name="remote_other_reason"]');
            if (ta) ta.value = ra.other_reason;
        }
    }

    if (prefillData.initial_mandays_split) {
        const im = prefillData.initial_mandays_split;
        const setId = (id, v) => { const el = document.getElementById(id); if (el && v) el.value = v; };
        setId('initial_md_total', im.initial_total);
        setId('initial_sa', im.initial_sa);
        setId('initial_rea', im.initial_rea);
    }
}

function resetB012Form() {
    // 1. Clear ISO and MDR specific containers
    const containers = ['#iso_fields', '#table_mdr', '#table_it'];
    
    containers.forEach(selector => {
        const container = document.querySelector(selector);
        if (!container) return;

        // Clear all text-like inputs and numbers
        container.querySelectorAll('input[type="text"], input[type="number"], input[type="date"], input[type="month"], textarea').forEach(el => {
            // Keep "N.A." for additional info if that's your default
            if (el.name === "additional_scope_info") el.value = "N.A.";
            else if (el.id === "review_at_ho_fixed_name") el.value = REVIEW_AT_HO_FIXED_NAME;
            else el.value = "";
        });

        // Reset all dropdowns to first option
        container.querySelectorAll('select').forEach(el => {
            el.selectedIndex = 0;
        });

        container.querySelectorAll('input[type="checkbox"]').forEach(el => {
            el.checked = false;
        });
    });
    initialiseAppendixBTickCells(document.getElementById('appendix_b_container') || document);

      const standardTableBody = document.getElementById('standard_status_table_body');
      if (standardTableBody) {
        standardTableBody.innerHTML = '<tr><td colspan="3" class="text-center text-muted">Select a lead to fetch the standard details.</td></tr>';
      }

      const standardField = document.getElementById('standard');
      const acknowledgeField = document.getElementById('acknowledge');
      if (standardField) standardField.value = '';
      if (acknowledgeField) acknowledgeField.value = '';

      renderEffectivePersonnelTableStructure(true);
      const personnelBody = document.getElementById('personnel_tbody');
      if (personnelBody) personnelBody.innerHTML = '';

    setAppendixAVisible(false, true);

    // 2. Clear visual badges for Auditors/Experts
    const audRef = document.getElementById('auditor-reference');
    const expRef = document.getElementById('expert-reference');
    const codeHolderRef = document.getElementById('code-holder-reference');
    if (audRef) audRef.innerHTML = '';
    if (expRef) expRef.innerHTML = '';
    if (codeHolderRef) codeHolderRef.innerHTML = '';

    // 3. Reset table totals visually
    ['reduction', 'increase'].forEach(prefix => {
        ['qms', 'ems', 'ohsms', 'enms', 'fsms', 'haccp', 'fssc'].forEach(col => {
            const el = document.getElementById(`${prefix}_total_${col}`);
            if (el) el.textContent = '0.00';
        });
    });

    const mandayTotal = document.getElementById('final_total_mandays');
    if (mandayTotal) mandayTotal.textContent = '';

    setReviewAtHoFixedName();
    refreshSelectionDisplay();
}
    // Auto-open saved form on addB012/?id=<b012_id>:
document.addEventListener('DOMContentLoaded', function () {
    const prefillRaw = (window.B012_CONFIG && window.B012_CONFIG.prefillRaw) || '';
    const prefillLeadId = (window.B012_CONFIG && window.B012_CONFIG.prefillLeadId) || '';
    const prefillStd = String((window.B012_CONFIG && window.B012_CONFIG.prefillStandardType) || '').toLowerCase();

    if (!prefillRaw || !prefillLeadId || !prefillStd) return;

    let prefillData = null;
    try {
        prefillData = JSON.parse(prefillRaw);
    } catch (e) {
        console.error('Prefill JSON parse error:', e);
        return;
    }

    const leadEl = document.getElementById('lead_id');
    const stdEl = document.getElementById('standard_type');
    if (!leadEl || !stdEl) return;

    leadEl.value = String(prefillLeadId);
    stdEl.value = prefillStd;

    // Show the right section — do NOT call handleSelectionChange (it resets + repopulates from B001)
    setElementVisible('#iso_fields', isFullReviewStandardType(prefillStd), 'block');
    setElementVisible('#table_mdr', false);
    setElementVisible('#table_it', isITStandardType(prefillStd), 'block');
    setElementVisible('#ai-action-bar', true, 'block');
    configureJustificationTables(prefillStd);
    applyStandardTypeMode(prefillStd);

    // Step 1: Build the structural DOM (personnel table, manday summary) using B001 data
    // but we will OVERRIDE values immediately after with saved data
    const selectedLead = getSelectedLead();
    if (selectedLead) {
        const b001 = getB001Content(selectedLead, prefillStd);
        if (isFullReviewStandardType(prefillStd)) {
            // Only call populateIsoFields to BUILD the table structure,
            // then immediately override with saved prefill values
            populateIsoFields(selectedLead, b001);
            populateReviewAndVerification(selectedLead);
        }
    }

    // Step 2: Override everything with saved DB values
    // Use longer timeout to ensure renderMandaySummary has finished building DOM
    setTimeout(() => {
        applyPrefillFromB012(prefillData);
        // Step 3: Recalculate after restore
        setTimeout(() => {
            calculatePersonnelTotals(false);
            calculateTableTotals('reduction_justifications_table');
            calculateTableTotals('increase_justifications_table');
            runSummaryCalculations();
            updateReviewerTechnicalString();
        }, 500);
    }, 400);
});


    const ARN_FIELD_NAMES = ['ap_arn_pra', 'ap_arn_ra', 'ap_arn_sa1', 'ap_arn_sa2', 'ap_arn_rea'];

    function getCyclePrefix() {
      const cycleNo = (document.getElementById('cycle_no')?.value || '0').trim() || '0';
      return `C${cycleNo}`;
    }

    function removeCycleFromArn(arn) {
      return String(arn || '')
        .trim()
        .replace(/^C\d+\//i, '')
        .replace(/^([^/]+)\/C\d+\//i, '$1/');
    }

    function addCycleToArn(arn) {
      const cleanArn = removeCycleFromArn(arn);
      if (!cleanArn) return '';

      const arnParts = cleanArn.split('/');
      if (arnParts.length > 1) {
        return `${arnParts[0]}/${getCyclePrefix()}/${arnParts.slice(1).join('/')}`;
      }

      return `${getCyclePrefix()}/${cleanArn}`;
    }

    function applyCycleToArnFields() {
      ARN_FIELD_NAMES.forEach(function (name) {
        const arnEl = document.querySelector('[name="' + name + '"]');
      if (arnEl && arnEl.value.trim()) {
        arnEl.value = addCycleToArn(arnEl.value);
      }
    });
}

    document.addEventListener('DOMContentLoaded', function () {
      const cycleEl = document.getElementById('cycle_no');
      if (cycleEl && !cycleEl.value) cycleEl.value = '0';
      if (cycleEl) cycleEl.addEventListener('change', applyCycleToArnFields);

      ARN_FIELD_NAMES.forEach(function (name) {
        const arnEl = document.querySelector('[name="' + name + '"]');
        if (arnEl) arnEl.addEventListener('blur', function () {
          if (arnEl.value.trim()) arnEl.value = addCycleToArn(arnEl.value);
        });
      });
    });



    // ----------------------------------------------------------------
    // BULK UPLOAD UTILITY
    // ----------------------------------------------------------------

    window.uploadBulkData = function () {
      const filesInput = document.querySelector('input[name=bulkData]');
      if (!filesInput || !filesInput.files.length) return;
      const reader = new FileReader();
      reader.onload = function (event) {
        const data = new Uint8Array(event.target.result);
        const workbook = XLSX.read(data, { type: 'array' });
        const sheetName = workbook.SheetNames[0];
        const worksheet = workbook.Sheets[sheetName];
        const jsonData = XLSX.utils.sheet_to_json(worksheet, { raw: false, defval: '', cellText: true });

        jsonData.forEach(function (row) {
          Object.keys(row).forEach(function (key) {
            const cleanKey = key.replace(/\s+/g, '');
            if (cleanKey !== key) { row[cleanKey] = row[key]; delete row[key]; }
          });
        });

        document.querySelector('input[name=jsonData]').value = JSON.stringify(jsonData);
        document.getElementById('formSubmit').submit();
      };
      reader.readAsArrayBuffer(filesInput.files[0]);
    };

  })();



  document.addEventListener('DOMContentLoaded', function () {
    if (!window.jQuery || !jQuery.fn.select2) return;

    function optionMarkup(option, icon, meta) {
      if (!option.id) return option.text;
      return jQuery(
        '<div class="b012-smart-option">' +
          '<span class="b012-smart-option-icon"><i class="' + icon + '"></i></span>' +
          '<span class="b012-smart-option-copy">' +
            '<span class="b012-smart-option-title"></span>' +
            '<span class="b012-smart-option-meta">' + meta + '</span>' +
          '</span>' +
        '</div>'
      ).find('.b012-smart-option-title').text(option.text).end();
    }

    function initialiseSmartSelect(selector, config) {
      const $select = jQuery(selector);
      if (!$select.length) return;
      if ($select.data('select2')) $select.select2('destroy');

      $select.select2({
        width: '100%',
        placeholder: config.placeholder,
        allowClear: true,
        dropdownCssClass: 'b012-smart-menu',
        minimumResultsForSearch: config.search ? 0 : Infinity,
        language: { noResults: function () { return 'No matching options found'; } },
        templateResult: function (option) { return optionMarkup(option, config.icon, config.meta); },
        templateSelection: function (option) { return option.text; }
      });
      $select.on('select2:open.b012Smart', function () {
        const $menu = jQuery('.select2-container--open .select2-dropdown').last();
        $menu.addClass('b012-smart-menu');
        $menu.find('.select2-search__field').attr('placeholder', config.search ? 'Type to search...' : '');
      });

      new MutationObserver(function () {
        $select.trigger('change.select2');
      }).observe($select[0], { childList: true });
    }

    initialiseSmartSelect('#lead_id', {
      placeholder: 'Search or select a lead',
      icon: 'ri-building-4-line',
      meta: 'Client lead',
      search: true
    });
    initialiseSmartSelect('#standard_type', {
      placeholder: 'Choose a standard type',
      icon: 'ri-award-line',
      meta: 'Certification scheme',
      search: false
    });

    window.setTimeout(function () {
      jQuery('#lead_id, #standard_type').trigger('change.select2');
    }, 500);
  });
}
