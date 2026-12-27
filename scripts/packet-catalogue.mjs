import { packetTutorial } from "./tutorial-videos.mjs";

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[character]);
}

// Public scope: seven groups / 19 tiers, reconciled to ProductMatrix(v4.0).docx.
// See docs/PACKET_OFFERING_RECONCILIATION_2026-12-19.md for source and exclusions.
export const packetGroups = [
  {
    number: "01",
    slug: "idea-ip-protection",
    category: "Intellectual Property",
    title: "Idea & IP Protection",
    description: "Document, structure, and protect ideas and inventions before an attorney, partner, or next-stage development conversation.",
    tiers: [
      {
        name: "Basic",
        timeline: "48–72 hours",
        outcome: "A clear, organized invention summary that turns an idea into something concrete and ready to move forward.",
        features: [
          {
            name: "20–50 Minute Intake Session",
            description: "A dedicated architectural review to extract your core concept. We move beyond surface-level ideas to identify the specific mechanical or digital logic that makes your invention unique.",
          },
          {
            name: "Core Invention Architecture (5–8 pages)",
            description: "A highly structured translation of your raw idea into a professional engineering format. We define the exact components, the mechanical flow, and the intended outcome without marketing fluff. This is the foundational blueprint required before any real development begins.",
          },
          {
            name: "1 Simple Logic Figure (Line Diagram)",
            description: "A clean visual representation of the core mechanism. This diagram strips away aesthetic noise to show exactly how the primary components interact, serving as the first visual proof of concept for potential partners.",
          },
          {
            name: "Core Feature List + Alternatives",
            description: "A definitive list of primary functions and potential variations. We document not just what the product does, but the specific \"alternative embodiments\" that could achieve the same result, widening the scope of your initial definition.",
          },
          {
            name: "Friction & Viability Snapshot",
            description: "A structured early-stage assessment of whether the concept can realistically work. The analysis stress-tests the idea against relevant physical or operational constraints, core operating logic, and anticipated customer or user behavior, while conducting a limited scan of readily identifiable alternatives and observable demand signals to show whether the space appears open, active, or crowded. It identifies the single most likely failure point, explains why that weakness could block development, adoption, or commercial traction, and distinguishes manageable friction from a potentially foundational weakness. The deliverable concludes with a preliminary viability classification, the principal assumptions requiring validation, and prioritized next steps for reducing the most consequential risk before significant capital is committed.",
          },
          {
            name: "Filing Checklist + Next Steps",
            description: "A prioritized roadmap for protecting your IP. We provide a clear, sequential list of actions required to move from this architectural draft to a formal provisional patent filing.",
          },
        ],
      },
      {
        name: "Standard",
        timeline: "4–6 business days",
        inheritedFrom: "Everything in Basic, plus:",
        outcome: "A structured, defensible invention packet suitable for patent discussions, partners, or next-stage development.",
        features: [
          {
            name: "Full Inventor Packet (8–14 pages)",
            description: "Expanded technical documentation ready for deeper review. This dossier includes detailed system logic, user flow descriptions, and mechanical constraints required for a patent attorney to begin their work.",
          },
          {
            name: "1–3 Complex Figures",
            description: "Detailed system and flow diagrams illustrating the mechanism. These visuals map the complete operational loop of the invention, providing a \"visual truth\" that complements the written architecture.",
          },
          {
            name: "\"Teaching-Away\" Argument",
            description: "The critical narrative required to prove your invention is truly novel. We analyze how current industry standards attempt to solve your problem and explicitly document why those standard methods fail. By proving your solution \"teaches away\" from the norm, we establish the foundation for a strong patent claim.",
          },
          {
            name: "Residual Risk Matrix",
            description: "A comprehensive grid detailing secondary risks (supply chain, user adoption, regulatory) to ensure you are building a viable business, not just a gadget. We identify the operational hurdles that often kill great inventions after the engineering is done.",
          },
          {
            name: "Alternative Embodiments (A-B-C Options)",
            description: "We map out multiple ways to physically build your invention to achieve the same result. By documenting these alternatives early, you widen your \"defensive moat,\" preventing competitors from easily designing around your primary idea.",
          },
          {
            name: "Light Prior-Art Scan (Standard)",
            description: "A targeted keyword search of existing patents to identify obvious roadblocks early. We highlight existing solutions that closely mirror your concept, allowing you to pivot your design.",
          },
        ],
      },
      {
        name: "Premium",
        timeline: "7–10 business days",
        inheritedFrom: "Everything in Standard, plus:",
        outcome: "A polished, attorney-ready invention package designed to maximize protection options and reduce future rework.",
        features: [
          {
            name: "Attorney-Ready Patent Dossier (15+ pages)",
            description: "A rigorous structural appendix designed to hand directly to counsel. This document uses the specific language and structure required for patent filings.",
          },
          {
            name: "1–5 High-Fidelity Diagrams",
            description: "Clean, consistent Mermaid.js logic visualizations. These diagrams provide an indisputable map of the invention's logic, suitable for inclusion in formal patent applications or investor due diligence rooms.",
          },
          {
            name: "Preliminary FTO (Freedom-To-Operate) Analysis",
            description: "A deep-dive assessment designed to determine if you can legally commercialize your product without infringing on active patents. We map your specific mechanisms against the \"minefield\" of the current intellectual property landscape to minimize the risk of catastrophic litigation.",
          },
          {
            name: "Claim-Theme Map",
            description: "We translate your engineering mechanics into the specific, strategic language that patent attorneys use to draft claims. This bridges the gap between the \"inventor's vision\" and the \"lawyer's reality.\"",
          },
          {
            name: "Strategic Pivot Recommendations",
            description: "If our logic audits detect a fatal flaw in your design, we do not simply reject the idea. We provide actionable, physics-based pivot strategies to rescue the core intent of your invention using alternative, viable mechanisms.",
          },
          {
            name: "Deep \"Teaching-Away\" Analysis",
            description: "Advanced forensic argumentation for non-obviousness. We construct a multi-layered narrative that proactively defends your invention against potential \"obviousness\" rejections by the patent office.",
          },
          {
            name: "Two Revision Rounds",
            description: "Iterative refinement to ensure the dossier is bulletproof. We work with you to fine-tune the technical language and visual diagrams until they perfectly represent your vision.",
          },
        ],
      },
    ],
  },
  {
    number: "02",
    slug: "business-foundation",
    category: "Business Foundation",
    title: "Business Foundation",
    description: "Build foundational strategic documents for a new business to launch with clarity, structure, and investor-ready confidence.",
    tiers: [
      {
        name: "Basic",
        timeline: "48–72 hours",
        outcome: "A clean, executable 30-day roadmap that eliminates launch-phase uncertainty.",
        features: [
          {
            name: "Comprehensive Intake Session",
            description: "Deep-dive into your business goals and constraints. We identify the specific market gap you intend to fill and the operational resources available to you.",
          },
          {
            name: "Core Business Concept Map (5–8 pages)",
            description: "A structural definition of your business logic. We outline the primary revenue streams, cost centers, and operational mechanics required to launch.",
          },
          {
            name: "Core Value Proposition Architecture",
            description: "Defining the exact problem you solve and the unique value you provide. We strip away generic marketing language to identify the specific \"pain killer\" your business offers to the market.",
          },
          {
            name: "Target Audience Avatar",
            description: "A data-driven profile of your ideal market segment. We define exactly who your first customer is, where they live online, and what psychological triggers drive their purchasing decisions.",
          },
          {
            name: "Basic Logic Stress Test",
            description: "A brutal audit of your core business assumptions. We test whether your proposed solution actually solves the stated problem, or if it creates a new, more expensive problem for the customer/client.",
          },
          {
            name: "30-Day Prioritized Action Roadmap",
            description: "A sequenced checklist to eliminate paralysis. We provide a step-by-step plan for the immediate actions required to move from \"concept\" to \"active project.\"",
          },
        ],
      },
      {
        name: "Standard",
        timeline: "3–5 business days",
        inheritedFrom: "Everything in Basic, plus:",
        outcome: "A deeper plan that structures your build, launch, and early operations with professional confidence.",
        features: [
          {
            name: "Comprehensive Foundation Dossier (8–14 pages)",
            description: "Expanded strategic documentation. This serves as the internal operating manual for the founder, covering all key aspects of the business launch.",
          },
          {
            name: "MVP Scope (Minimum Viable Product)",
            description: "We ruthlessly cut \"nice-to-have\" features to define the absolute minimum product required to enter the market and start generating revenue. This prevents \"feature creep\" and preserves your initial capital.",
          },
          {
            name: "Basic Go-To-Market (GTM) Strategy",
            description: "Initial pricing and sales channel definition. We identify the most efficient path to your first 100 customers, focusing on low-cost, high-impact channels.",
          },
          {
            name: "Corporate Governance & Formation Roadmap",
            description: "We provide a clear roadmap and template documents for establishing your legal entity (LLC or C-Corp). This ensures your foundational structure is investor-ready from day one.",
          },
          {
            name: "Competitor Friction Analysis",
            description: "Identifying where competitors are weak and where you can win. We analyze the market leaders to find the specific gaps in their service that you can exploit.",
          },
          {
            name: "90-Day Strategic Execution Roadmap",
            description: "A quarter-long plan for build and launch. We map out the critical milestones for your first three months to ensure sustained momentum.",
          },
        ],
      },
      {
        name: "Premium",
        timeline: "5–7 business days",
        inheritedFrom: "Everything in Standard, plus:",
        outcome: "A robust, long-range strategic dossier providing the modeling and capital alignment needed to execute and scale.",
        features: [
          {
            name: "Investor-Grade Foundation Dossier (15+ pages)",
            description: "High-status documentation ready for stakeholder review. This comprehensive guide serves as the primary diligence document for partners, co-founders, and early investors.",
          },
          {
            name: "Unit Economics Audit",
            description: "The foundational math of your business broken down to a single transaction. We calculate your exact cost to acquire a customer (CAC) against their lifetime value (LTV) to prove to investors that the business is mathematically capable of scaling.",
          },
          {
            name: "Competitive Positioning & Differentiation Matrix",
            description: "A visual grid of your market standing. We plot your business against key competitors to visually demonstrate your unique value proposition.",
          },
          {
            name: "Scalable Team & Operations Planning Framework",
            description: "A blueprint for hiring and delegation. We identify the key roles you need to fill in the first 12 months to transition from \"Founder-led\" to \"Team-led.\"",
          },
          {
            name: "Investor-Readiness & Capital Alignment",
            description: "Positioning your company for angel or VC investment. We define the specific metrics and milestones you need to hit to unlock institutional capital.",
          },
          {
            name: "12-Month Phased Strategic Dossier",
            description: "A full year-one operational plan. This detailed timeline maps revenue targets, product releases, and hiring gates for the entire first year.",
          },
          {
            name: "Two Revision Rounds",
            description: "In-depth refinement of the unit economics and strategy. We stress-test the financial assumptions with you to ensure they hold up to investor scrutiny.",
          },
        ],
      },
    ],
  },
  {
    number: "03",
    slug: "business-plans",
    category: "Business Planning",
    title: "Business Plans",
    description: "Prepare professional business-plan documents for lenders, investors, and institutional stakeholders.",
    tiers: [
      {
        name: "Basic",
        timeline: "48–72 hours",
        outcome: "A professional, structured funding narrative designed to capture lender interest and provide clarity on your financial mission.",
        features: [
          {
            name: "Comprehensive Narrative Intake",
            description: "Extracting the core story of the business. We interview you to uncover the emotional and logical hooks that will drive your funding narrative.",
          },
          {
            name: "Narrative Architecture (5–8 pages)",
            description: "The core story of your business designed specifically for lenders or early grant applications. We structure your vision into a professional format that communicates competence and realistic market understanding.",
          },
          {
            name: "Executive Summary Tailored to Funding Goals",
            description: "A high-impact opening statement optimized for review. This summary is engineered to grab the attention of a loan officer or grant reviewer in the first 60 seconds.",
          },
          {
            name: "Core Mission, Vision, & Value Prop Architecture",
            description: "Defining the \"Soul\" of the company. We articulate the deeper purpose behind your business to build emotional resonance with stakeholders.",
          },
          {
            name: "1-Year Pro-Forma Financial Summary",
            description: "High-level revenue and expense projection. We map out the expected cash flow for the first 12 months to demonstrate financial solvency.",
          },
          {
            name: "Basic Marketing & Sales Strategy Logic",
            description: "How you will acquire your first customers. We outline the primary channels and tactics you will use to generate initial revenue.",
          },
        ],
      },
      {
        name: "Standard",
        timeline: "3–5 business days",
        inheritedFrom: "Everything in Basic, plus:",
        outcome: "A high-status investor-ready architecture that demonstrates market viability and financial strategy to secure growth capital.",
        features: [
          {
            name: "Growth-Stage Business Plan (8–14 pages)",
            description: "A detailed plan for scaling operations. This document goes beyond the launch to explain how the business captures market share in years 2 and 3.",
          },
          {
            name: "Comprehensive Market & Competitive Analysis",
            description: "Deep research into your industry landscape. We provide data-driven evidence of the market opportunity and the weaknesses of incumbent players.",
          },
          {
            name: "SWOT & Risk Mitigation Framework",
            description: "Analysis of Strengths, Weaknesses, Opportunities, and Threats. We don't just list risks; we provide actionable mitigation strategies for each one.",
          },
          {
            name: "Operations & Implementation Roadmap",
            description: "How the plan translates to daily action. We define the specific operational steps required to execute the growth strategy.",
          },
          {
            name: "Detailed Unit Economics Analysis",
            description: "Breakeven analysis per unit sold. We prove the profitability of your core transaction model to validate the business case.",
          },
          {
            name: "5-Year Pro-Forma Forecast",
            description: "A detailed, line-by-line financial projection spanning 60 months. We map your expected revenue, operational burn rate, and capital expenditures to demonstrate exactly when the company will reach profitability.",
          },
        ],
      },
      {
        name: "Premium",
        timeline: "5–7 business days",
        inheritedFrom: "Everything in Standard, plus:",
        outcome: "A full-spectrum institutional capital package designed for angel, VC, and institutional stakeholders.",
        features: [
          {
            name: "60+ Page Strategic Business Dossier",
            description: "The definitive \"Black Book\" of your business. This comprehensive volume covers every aspect of your strategy, operations, and financial planning in exhaustive detail.",
          },
          {
            name: "Full-Spectrum Capital Package (15+ pages)",
            description: "Dedicated investment materials. A concise, high-impact summary designed specifically for the due diligence phase of venture capital fundraising.",
          },
          {
            name: "In-Depth Industry Data & Benchmarking",
            description: "Grounding projections in real-world metrics. We compare your financial model against industry standards to prove your assumptions are realistic and achievable.",
          },
          {
            name: "Investor Narrative & Valuation Logic",
            description: "The strategic story justifying your current valuation and future capital requirements. This narrative connects your operational metrics to your funding ask, ensuring alignment with institutional expectations.",
          },
          {
            name: "Executive Summary Tailored for VC/Institutional Review",
            description: "Optimized for high-level decision makers. A punchy, data-rich summary that communicates the investment opportunity in language VCs understand.",
          },
          {
            name: "Two Revision Rounds",
            description: "Fine-tuning the narrative for maximum impact. We work with you to sharpen the language and polish the financial logic until it is ready for the boardroom.",
          },
        ],
      },
    ],
  },
  {
    number: "04",
    slug: "operating-design",
    category: "Operations",
    title: "Operating Design",
    description: "Define the workflows, systems, and operating design needed for more consistent execution and scalable operations.",
    tiers: [
      {
        name: "Basic",
        timeline: "1–4 business days",
        outcome: "Clarified core operations and a 30-day roadmap ready for immediate team execution.",
        features: [
          {
            name: "Tactical Process Intake & Gap Identification",
            description: "We audit your current daily operations to find where time and capital are \"leaking.\" We identify the specific manual tasks and communication bottlenecks that are preventing your business from scaling efficiently.",
          },
          {
            name: "Core Workflow Map (5–8 pages)",
            description: "Visualizing the current state of operations. We create a clear diagram of how work moves through your company, highlighting friction points.",
          },
          {
            name: "Core Workflow Architecture (Mermaid.js Diagrams)",
            description: "Logic maps of key processes. We translate your workflow into code-based diagrams that are easy to update and share with your team.",
          },
          {
            name: "Primary SOP (Standard Operating Procedure) Framework",
            description: "The \"How-To\" guide for your most critical business process. We document the exact steps required to execute your core task consistently.",
          },
          {
            name: "Tech-Stack Logic Audit (Basic)",
            description: "Identifying software bottlenecks. We review your current software tools to ensure they are necessary and integrated.",
          },
          {
            name: "30-Day Efficiency Roadmap",
            description: "Prioritized fixes for immediate gain. A checklist of low-hanging fruit to immediately improve your team's productivity.",
          },
        ],
      },
      {
        name: "Standard",
        timeline: "3–6 business days",
        inheritedFrom: "Everything in Basic, plus:",
        outcome: "Integrated workflows and optimized tech-stack logic that significantly reduces operational friction.",
        features: [
          {
            name: "Integrated Operations Dossier (8–14 pages)",
            description: "Detailed operational documentation. A comprehensive manual that defines how the different parts of your business interact.",
          },
          {
            name: "Detailed Functional Process Mapping",
            description: "Mapping every step of the value chain. We visualize the end-to-end journey of your product or service, from order to delivery.",
          },
          {
            name: "Workflow Optimization & Bottleneck Remediation",
            description: "Engineering solutions to speed up work. We propose specific process changes to eliminate delays and reduce error rates.",
          },
          {
            name: "Integrated Tech-Stack Implementation Priority List",
            description: "A plan for software consolidation. We identify which tools to keep, which to cut, and how to connect them for automated data flow.",
          },
          {
            name: "Department-Level SOP Design",
            description: "Expanding SOPs to specific business units. We create tailored operating procedures for sales, marketing, and fulfillment teams.",
          },
          {
            name: "Operational Ownership & Handoff Matrix",
            description: "A structured accountability matrix that converts the client's workflows and SOPs into clearly assigned operating responsibilities. It maps current or planned roles—including multiple roles performed by a solo founder—to each critical process, identifying who performs, approves, supports, and receives every operational handoff. It defines required inputs and outputs, approval rights, escalation triggers, and unresolved ownership gaps. The matrix concludes with prioritized corrections designed to eliminate duplicated responsibility, missed handoffs, unclear authority, and excessive founder dependency.",
          },
          {
            name: "Tech-Stack Logic Audit (Advanced)",
            description: "A forensic review of the software tools you use to run your business. We ensure your platforms communicate properly, eliminate redundant subscriptions, and design an architecture that automates repetitive administrative labor.",
          },
        ],
      },
      {
        name: "Premium",
        timeline: "5–7 business days",
        inheritedFrom: "Everything in Standard, plus:",
        outcome: "A robust, end-to-end operating system designed to scale the business with minimal founder dependency.",
        features: [
          {
            name: "End-to-End Operating System (15+ pages)",
            description: "The complete manual for running the company. This \"OS\" allows the business to function efficiently even when the founder is not present.",
          },
          {
            name: "End-to-End Operational Analysis (Stakeholder Logic)",
            description: "We analyze how humans (employees, vendors, clients) interact with your automated systems. We map out the exact points of frustration where users abandon your process, and design specific operational pivots to ensure seamless execution.",
          },
          {
            name: "Complete Workflow & Custom SOP Library Design",
            description: "A full suite of operational protocols. We build a comprehensive library of SOPs covering every major function of the business.",
          },
          {
            name: "Implementation Checklists & Management Templates",
            description: "Tools for managers to enforce the system. We provide the checklists and scorecards your managers need to ensure team compliance.",
          },
          {
            name: "6-Month Phased Operational Scaling Roadmap",
            description: "A detailed plan for hiring, training, and delegating as your business grows. We map the operational evolution required to support your growth targets.",
          },
          {
            name: "Operational Resilience & Exception-Response Playbook",
            description: "A premium playbook for maintaining essential operations when routine processes fail or unexpected exceptions occur. It identifies operational single points of failure involving personnel, technology, information, approvals, and service delivery, then assigns early-warning indicators, response owners, escalation thresholds, temporary workarounds, and recovery sequences. Its scope is ongoing operating continuity—not launch-day incidents, vendor or supply-chain risk, or general business strategy. The playbook concludes with recovery priorities and a post-incident review framework designed to reduce founder dependency and strengthen organizational resilience.",
          },
        ],
      },
    ],
  },
  {
    number: "05",
    slug: "execution-partnerships",
    category: "Execution & Partnerships",
    title: "Execution & Partnerships",
    description: "Prepare bid packets, partnership frameworks, and execution documents for contractors, consultants, and project-based businesses.",
    tiers: [
      {
        name: "Basic",
        timeline: "48–72 hours",
        outcome: "A professional bid packet that eliminates scope creep and allows projects to move forward with documented confidence.",
        features: [
          {
            name: "20–50 min Intake Session",
            description: "Defining the partnership goals. We determine exactly what you need from a partner and what you are willing to offer in return.",
          },
          {
            name: "Partnership Strategy Outline (5–8 pages)",
            description: "A framework for negotiation. We outline the key terms and deal structures that will protect your interests.",
          },
          {
            name: "Strategic Project Scope Definition",
            description: "A tightly defined document outlining exactly what you will deliver, for what price, and on what timeline. This eliminates scope creep and sets clear boundaries for the engagement.",
          },
          {
            name: "Standardized Bid/Proposal Architecture",
            description: "A template for professional bidding. We provide a clean, high-status format for submitting proposals to potential clients.",
          },
          {
            name: "Budget Framework for Pricing Clarity",
            description: "Ensuring financial transparency. We structure your pricing to make it easy for the client to say yes while protecting your margins.",
          },
          {
            name: "High-Level Project Execution Timeline",
            description: "Visualizing the project phases. A clear roadmap showing the client exactly when milestones will be achieved.",
          },
        ],
      },
      {
        name: "Standard",
        timeline: "3–5 business days",
        inheritedFrom: "Everything in Basic, plus:",
        outcome: "A structured decision-ready packet that speeds up client approvals and significantly reduces project financial risk.",
        features: [
          {
            name: "Strategic Execution Dossier (8–14 pages)",
            description: "Detailed execution planning. A comprehensive manual for managing the project from kickoff to closeout.",
          },
          {
            name: "Detailed Milestone & Deliverable Mapping",
            description: "We define specific deliverables for each milestone.",
          },
          {
            name: "Full Budget & Material Allowance Structure",
            description: "Detailed financial controls. We map out every line item of cost to prevent budget overruns.",
          },
          {
            name: "Vendor Comparison Matrix",
            description: "An apples-to-apples, data-driven grid comparing your potential manufacturing or software partners. We strip away the marketing claims to evaluate them purely on cost, latency, reliability, and security, allowing you to make emotionless executive decisions.",
          },
          {
            name: "Bid Scope Architecture",
            description: "Advanced scoping to prevent creep. We create rigorous definitions of \"Out of Scope\" work to protect you from unpaid labor.",
          },
          {
            name: "Editable Bid Packet Source Files",
            description: "Giving the client control over future bids. We provide the native files so you can reuse this successful proposal architecture for future clients.",
          },
        ],
      },
      {
        name: "Premium",
        timeline: "5–7 business days",
        inheritedFrom: "Everything in Standard, plus:",
        outcome: "A robust governance package designed for complex, high-stakes projects requiring institutional-level decision-making.",
        features: [
          {
            name: "Investor-Grade Execution Package (15+ pages)",
            description: "High-status documentation for stakeholders. A comprehensive execution plan designed to reassure institutional partners of your capability.",
          },
          {
            name: "Partnership Governance Framework",
            description: "The structural rules for managing external entities. We define the exact metrics (SLAs), communication protocols, and exit clauses required to control a CDMO or high-level strategic partner without losing your intellectual property.",
          },
          {
            name: "Supply Chain De-Risking Strategy",
            description: "A plan to identify and mitigate potential failures in your manufacturing or supply chain. We map out alternative vendors and contingency plans.",
          },
          {
            name: "End-to-End Multi-Phase Bid Package Creation",
            description: "Complex bidding architecture. We structure large-scale proposals into manageable phases to reduce client risk and accelerate approval.",
          },
          {
            name: "Advanced Change-Order & Risk Planning Framework",
            description: "Protocols for managing project changes. We define the exact process for approving changes to the original scope.",
          },
          {
            name: "Structural Contract Template (Non-Binding)",
            description: "A starting point for legal agreements. We provide a solid structural template for your final contract (to be reviewed by counsel).",
          },
        ],
      },
    ],
  },
  {
    number: "06",
    slug: "launch-revenue-ready",
    category: "Launch & Revenue",
    title: "Launch & Revenue Ready",
    description: "Build the digital launch system, customer-facing presence, and revenue infrastructure needed for an organized market entry.",
    tiers: [
      {
        name: "Basic",
        timeline: "5–7 business days",
        outcome: "A professional, ready-to-launch digital presence designed to convert visitors into documented leads immediately.",
        features: [
          {
            name: "Strategic Launch Kickoff & Discovery",
            description: "Defining the launch goals. We identify your primary conversion metrics and target audience behavior.",
          },
          {
            name: "Launch Sequence Outline (5–8 pages)",
            description: "A step-by-step plan for Day 1. We map out the exact sequence of events required to take your product live.",
          },
          {
            name: "One-Page Custom Framer Website",
            description: "A high-conversion landing page for your product or service. A visually stunning, fast-loading site designed to capture attention.",
          },
          {
            name: "High-Conversion Lead Capture Architecture",
            description: "A system designed to turn website traffic into paying customers. We integrate forms and calls-to-action that drive user engagement.",
          },
          {
            name: "Domain Mapping & Primary SEO Setup",
            description: "Basic technical foundation. We ensure your site is visible to search engines and connected to your custom domain.",
          },
          {
            name: "Basic Go-Live Checklist",
            description: "Ensuring nothing is missed at launch. A final quality assurance list to prevent launch-day errors.",
          },
        ],
      },
      {
        name: "Standard",
        timeline: "7–10 business days",
        inheritedFrom: "Everything in Basic, plus:",
        outcome: "A comprehensive digital build blueprint for your storefront.",
        features: [
          {
            name: "Comprehensive Deployment Dossier (8–14 pages)",
            description: "Full documentation of the digital build. A manual explaining how your website works and how to manage it.",
          },
          {
            name: "Up to 5-Page Integrated Framer Site",
            description: "An expanded website with pages for your product, pricing, and contact information. A complete digital footprint for your brand.",
          },
          {
            name: "Full Brand Messaging & Professional Copywriting",
            description: "High-status text for the site. We write compelling copy that communicates your unique value proposition clearly.",
          },
          {
            name: "Lead Routing & Basic CRM Integration",
            description: "Automating the sales funnel. We connect your website to a CRM to automatically organize incoming leads.",
          },
          {
            name: "Integrated Site Analytics & Tracking",
            description: "Measuring success from Day 1. We set up the tools you need to track visitor behavior and conversion rates.",
          },
          {
            name: "Digital Build Logic",
            description: "The architectural blueprint for your digital storefront or application. We define the exact user flow, integration points, and hosting requirements necessary to capture revenue on Day 1.",
          },
        ],
      },
      {
        name: "Premium",
        timeline: "10–14 business days",
        inheritedFrom: "Everything in Standard, plus:",
        outcome: "A high-performance revenue engine ready for scale, featuring advanced integrations and professional-grade performance tuning.",
        features: [
          {
            name: "End-to-End Launch System (15+ pages)",
            description: "The complete manual for the digital business. A comprehensive guide to managing your online revenue engine.",
          },
          {
            name: "Payment Gateway or Membership Integration",
            description: "The technical setup to accept credit cards or run a subscription service directly on your site. We ensure you can take money from Day 1.",
          },
          {
            name: "Advanced SEO & Performance Optimization",
            description: "Tuning for speed and search ranking. We optimize the site’s code and structure for maximum visibility and performance.",
          },
          {
            name: "Content Management System (Blog/Portfolio)",
            description: "Tools for ongoing content updates. We build a system that allows you to easily add new products or articles without coding.",
          },
          {
            name: "One-Time Deployment Protocol",
            description: "We define the exact sequence of events required to push your product live to the public. We explicitly map the handover of all digital keys, credentials, and codebases, ensuring you have 100% independent control of your revenue engine post-launch.",
          },
          {
            name: "Day-1 Crisis Mitigation Plan",
            description: "Protocols for handling launch-day failures. A contingency plan for technical issues or traffic spikes.",
          },
          {
            name: "60-Day Post-Launch Technical Guidance",
            description: "Extended support window. We remain available to troubleshoot and optimize the site for two months after launch.",
          },
        ],
      },
    ],
  },
  {
    number: "07",
    slug: "the-all-in-master-bundle",
    category: "Master Bundle",
    title: "The All-In (Master Bundle)",
    description: "Bring the six core packet groups together as one comprehensive enterprise-architecture engagement.",
    tiers: [
      {
        name: "The Premium Vault",
        timeline: "30–45 Business Days",
        outcome: "The Complete Enterprise Architecture. A polished, fully-functional business professionally vetted, documented, and built from the ground up for maximum market velocity.",
        features: [
          {
            name: "The Model",
            description: "Commit to the full journey from Idea to Launch. You can mix and match Basic, Standard, and Premium tiers across Packets 1 through 6 based on your specific needs.",
          },
          {
            name: "The Advantage",
            description: "A full 6-Packet bundle.",
          },
          {
            name: "The Deliverable",
            description: "This transforms a raw concept into a fully audited, legally defended, and operationally scalable enterprise vehicle. Includes priority intake and direct alignment of your IP strategy with your 5-year financial models.",
          },
        ],
      },
    ],
  },
];

export function packetExplorerHtml(prefix, portalUrl) {
  return `<div class="packet-explorer">${packetGroups.map((group) => {
    const cardId = `${prefix}-${group.slug}`;
    const tutorial = packetTutorial(group.number);
    const tiers = group.tiers.map((tier, index) => {
      const features = tier.features.map((feature) => `<li><details class="packet-offering"><summary>${escapeHtml(feature.name)}</summary><p>${escapeHtml(feature.description)}</p></details></li>`).join("");
      const inherited = tier.inheritedFrom ? `<p class="packet-tier__inherited">${escapeHtml(tier.inheritedFrom)}</p>` : "";
      return `<section class="packet-tier" aria-labelledby="${cardId}-tier-${index}"><div class="packet-tier__heading"><h4 id="${cardId}-tier-${index}">${escapeHtml(tier.name)}</h4><p class="packet-tier__timeline">${escapeHtml(tier.timeline)}</p></div><p class="packet-tier__outcome">${escapeHtml(tier.outcome)}</p>${inherited}<p class="packet-tier__label">Included offerings</p><ul class="packet-tier__features">${features}</ul></section>`;
    }).join("");
    return `<article id="${cardId}" class="packet-card" data-packet-card><details class="packet-card__details"><summary><span class="packet-card__summary"><span class="icon-badge" aria-hidden="true">${escapeHtml(group.number)}</span><span><span class="packet-card__category">${escapeHtml(group.category)}</span><h3>${escapeHtml(group.title)}</h3><p>${escapeHtml(group.description)}</p></span></span><span class="packet-card__prompt"><span>View all tiers</span><span aria-hidden="true">↓</span></span></summary><div class="packet-card__body"><p class="packet-card__all-tiers">Every tier is shown side by side when space allows. On smaller screens, the same details reflow into one readable column.</p><div class="packet-tier-comparison" role="group" aria-label="${escapeHtml(group.title)} tier comparison">${tiers}</div><a class="packet-explorer__cta" href="${portalUrl}" data-portal-link>Explore this packet in the portal <span aria-hidden="true">→</span></a></div></details><a class="packet-card__tutorial" href="/tutorials.html#${tutorial.anchor}">Watch Packet ${escapeHtml(group.number)} tutorial <span aria-hidden="true">→</span></a></article>`;
  }).join("")}</div>`;
}
