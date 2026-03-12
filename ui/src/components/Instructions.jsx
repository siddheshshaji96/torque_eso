import React, { useState } from "react";

import email_settings_image from '../assets/email_settings.png'
import email_basics_image from '../assets/email_basics.png'
import email_locales_image from '../assets/email_locales.png'
import save_as_draft_image from '../assets/save_as_draft.png'
import email_content_blocks_image from '../assets/email_content_blocks.png'

const steps = [
    {
        title: "Configure Email Settings",
        description: "In this tab, the Trigger Settings are configured as an interaction event.",
        image: email_settings_image
    },
    {
        title: "Configure Email Basics",
        description: "From the vertical menu under the Content Creation tab, the email basics are set up — this includes only the subject line and the 'From' (name) field.",
        image: email_basics_image
    },
    {
        title: "Configure Content Blocks",
        description: "From the vertical menu under the Content Creation tab, the content blocks are configured — this includes only the headline and body text.",
        image: email_content_blocks_image
    },
    {
        title: "Configure Locales",
        description: "From the vertical menu under the Content Creation tab, the blocks are configured by selecting the first matching locale.",
        image: email_locales_image
    },
    {
        title: "Save as Draft",
        description: "When changes are made and the button state changes from disabled to enabled, the button is clicked to save as a draft.",
        image: save_as_draft_image
    }
];

export default function Instructions() {
    const [openIndexes, setOpenIndexes] = useState([]);
    const toggleStep = (index) => {
        setOpenIndexes((prev) =>
            prev.includes(index) ? prev.filter((i) => i !== index) : [...prev, index]
        );
    };
    return (
        <div >
            <h1 className="text-3xl font-bold text-bmwDark mb-4">Simulation Steps</h1>
            <ul style={{ listStyle: "none", padding: 0 }}>
                {steps.map((step, index) => (
                    <li key={index} style={{ marginBottom: "1rem", padding: "1rem", border: "1px solid #ddd", borderRadius: "8px" }}>
                        <button
                            onClick={() => toggleStep(index)}
                            style={{
                                background: "none",
                                border: "none",
                                fontSize: "1rem",
                                fontWeight: "bold",
                                cursor: "pointer",
                                textAlign: "left",
                                width: "100%"
                            }}
                        >
                            {openIndexes.includes(index) ? "▼ " : "▶ "} {step.title}
                        </button>
                        {openIndexes.includes(index) && (
                            <div>
                                <p style={{ marginTop: "0.5rem", marginBottom: "1.0rem"  }}>{step.description}</p>
                     
                                <img src={step.image} alt="email settings" />
                            </div>
                        )}
                    </li>
                ))}
            </ul>
        </div>
    );
}
