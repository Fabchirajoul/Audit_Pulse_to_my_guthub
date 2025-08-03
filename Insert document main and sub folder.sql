USE [AuditPlanningDatabase]
GO

USE [AuditPlanningDatabase]
GO

INSERT INTO [dbo].[Planning_Documents]
           ([sub_folder_name])
     VALUES
          ('Risk-Based Audit Planning'),
		  ('Minutes and Reports'),
		  ('Component Audit Planning and Communication'),
		  ('Business Processes'),
		  ('Risk Assessment and Response');
GO




INSERT INTO [dbo].[Planning_Documents_SUb_folder_items]
           ([created_at]
           ,[uploaded_by]
           ,[sub_folder_name]
           ,[sub_folder_template])
     VALUES

	 (GETDATE(), 'rajourf@uj.ac.za', 'Risk-Based Audit Planning', 'Overall Understanding of the Municipality and Its Environment'),
	 (GETDATE(), 'rajourf@uj.ac.za', 'Risk-Based Audit Planning', 'Audit Action Plan (Upload)'),
	 (GETDATE(), 'rajourf@uj.ac.za', 'Risk-Based Audit Planning', 'Risk Assessment (Risk Register)'),
	 (GETDATE(), 'rajourf@uj.ac.za', 'Risk-Based Audit Planning', 'Annual Internal  Audit Plan'),


	  (GETDATE(), 'rajourf@uj.ac.za', 'Minutes and Reports', 'Committee Meeting Minutes'),
	  (GETDATE(), 'rajourf@uj.ac.za', 'Minutes and Reports', 'Prior Year Annual Financial Statements'),
	  (GETDATE(), 'rajourf@uj.ac.za', 'Minutes and Reports', 'Fraud Reports and Whistle Blowing'),
	  (GETDATE(), 'rajourf@uj.ac.za', 'Minutes and Reports', 'Strategic Documents'),
	  (GETDATE(), 'rajourf@uj.ac.za', 'Minutes and Reports', 'Policies'),

	  (GETDATE(), 'rajourf@uj.ac.za', 'Component Audit Planning and Communication', 'Audit Team'),
	  (GETDATE(), 'rajourf@uj.ac.za', 'Component Audit Planning and Communication', 'Engagement Letters'),
	  (GETDATE(), 'rajourf@uj.ac.za', 'Component Audit Planning and Communication', 'Minutes of Meetings'),


	  (GETDATE(), 'rajourf@uj.ac.za', 'Business Processes', ' Business Processes'),

	  (GETDATE(), 'rajourf@uj.ac.za', 'Risk Assessment and Response', ' Risk Assessment and Response');
GO


